"""Document search: devkit's ranking (``devkit_dist.features.search``) with the document search policy.

Knowledge-only requests project current pages and glossary entries, keyed by address.
All other selections retain the whole-document policy:

- **Candidates** are the indexed documents (``documents.DocumentIndex``), without the historical ones
  (``DocumentIndex.is_browsing_historical``: completed or returned bundles, closed milestones, terminal statuses) unless
  ``history``, optionally narrowed to some kinds.
- **Fields**: a document's ID and its English ``summary`` are its metadata, ranked lexically and densely (the ID
  alone when it has no summary); the title, the area and the body after the frontmatter are ranked lexically only,
  in whatever language they are written. Measured on benchmark documents (Korean titles and bodies, English paraphrase
  queries), hybrid MRR rose from 0.54 (ID, title and area embedded) to 0.70 (ID alone) and 0.81 (ID and summary);
  embedding whole bodies did worse than the ID alone.
- **Pinning**: a query equal to a document's ID, an alias, its workspace-relative path or file name
  (case-insensitive) puts that document first, whatever the ranking. A bundle anchor's file name (``design.md``,
  the ``layout_anchor`` of an ``area-bundle`` kind) is shared by every bundle of the kind and pins none.
- **Glossary expansion**: global and selected registered namespace background glossary files (optional; ``terms: [{primary, synonyms: [...]}]``) adds a term's
  whole synonym cluster to the query when the query contains any of its terms, compared as ``tokenize`` words.
  Terms of different clusters with the same words (``C++`` and ``C#`` both tokenize to ``c``) expand to both
  clusters merged, so no cluster is lost.
"""

from __future__ import annotations

from collections.abc import Callable, Collection, Sequence
from dataclasses import dataclass
from pathlib import Path

import yaml
from devkit.advisory import AdvisoryError
from devkit_core.base.usecase import BaseUseCase
from devkit_core.core import FrontmatterError
from devkit_core.core.frontmatter import parse
from devkit_core.core.yaml import safe_load
from devkit_dist.base.docs_layout import GROUPED
from devkit_dist.features.search import SearchContribution, SearchDocument, SearchIndex, SearchMode, tokenize

from devkit_docs.base.errors import DocumentInvalidWarning, GlossaryInvalidError
from devkit_docs.features.documents import Document, DocumentIndex, Kind, definition
from devkit_docs.features.documents.repositories.index import read_only_index
from devkit_docs.features.documents.services.knowledge import Sense, check_topic, declaration_line, senses
from devkit_docs.features.documents.services.passage_ranking import PassageRanking
from devkit_docs.features.documents.usecases.browse import NamespaceScope

GLOSSARY_PATH = f"docs/{GROUPED['steering']}/glossary.yaml"
DEFAULT_LIMIT = 10
# The similarity floor of devkit's playbook search: keeps the hybrid gain, drops the long tail.
DEFAULT_MIN_SIMILARITY = 0.35


@dataclass(frozen=True)
class Addition:
    term: str
    origin: str


@dataclass(frozen=True)
class QueryMember:
    """Original input, prepared ranking text and the first ordinal for that text."""

    query: str
    expanded: str
    vote: int
    additions: tuple[Addition, ...] = ()


@dataclass(frozen=True)
class Pin:
    ordinal: int
    reason: str


@dataclass(frozen=True)
class SourceMatch:
    address: str
    topic: str
    section: str
    line: int
    reason: str


@dataclass(frozen=True)
class SpecHit:
    """A ranked document; ``score`` is ``None`` for a pinned exact match."""

    document: Document
    score: float | None
    pinned: bool
    contributions: tuple[SearchContribution, ...]
    pins: tuple[Pin, ...]
    source: SourceMatch | None = None


@dataclass(frozen=True)
class SpecSearchResult:
    query: str
    expanded: str
    mode: SearchMode
    hits: list[SpecHit]
    queries: tuple[QueryMember, ...]
    warnings: tuple[DocumentInvalidWarning, ...] = ()


def load_glossary(root: Path, paths: Sequence[str] | None = None) -> dict[tuple[str, ...], list[str]]:
    """Merge synonym files in the supplied order; missing files contribute no terms.

    The default is the global register. The search use case supplies its registered namespace selection.
    Token collisions union clusters, preserving the first occurrence of each term.
    """
    index: dict[tuple[str, ...], list[str]] = {}
    if paths is None:
        paths = (GLOSSARY_PATH,)
    for relative in paths:
        path = root / relative
        if not path.is_file():
            continue

        def invalid(detail: str, source: str = relative) -> GlossaryInvalidError:
            return GlossaryInvalidError(
                f"{source}: {detail}",
                target_files=[source],
                fix=f"Correct {source}: terms is a list of mappings, each with a primary string and an optional "
                "synonyms list of strings",
            )

        try:
            data = safe_load(path.read_text(encoding="utf-8"), source=relative) or {}
        except (OSError, UnicodeDecodeError, yaml.YAMLError) as exc:
            raise invalid(str(exc)) from exc
        terms = data.get("terms", []) if isinstance(data, dict) else None
        if not isinstance(terms, list):
            raise invalid("terms must be a list of {primary, synonyms}")
        for term in terms:
            if not isinstance(term, dict) or not isinstance(term.get("primary"), str):
                raise invalid("every term needs a primary string")
            synonyms = term.get("synonyms", [])
            if not isinstance(synonyms, list) or not all(isinstance(s, str) for s in synonyms):
                raise invalid(f"synonyms of {term['primary']} must be a list of strings")
            cluster = [term["primary"], *synonyms]
            for word in cluster:
                words = tuple(tokenize(word))
                if words:
                    index[words] = list(dict.fromkeys([*index.get(words, []), *cluster]))
    return index


def _contains(words: list[str], sequence: tuple[str, ...]) -> bool:
    """Whether ``sequence`` occurs in ``words`` as consecutive words."""
    width = len(sequence)
    return any(tuple(words[start : start + width]) == sequence for start in range(len(words) - width + 1))


def expand_query(
    query: str,
    glossary: dict[tuple[str, ...], list[str]],
    *,
    external: Sequence[Sense] = (),
    additions: list[Addition] | None = None,
) -> str:
    """``query`` followed by the synonym clusters of the glossary terms it contains.

    Terms and query are compared as devkit's ``tokenize`` words, so ``Work_Scope`` matches the term ``work-scope``
    and ``cafe`` the term ``café``; a term of several words matches them consecutively.
    """
    if not glossary and not external:
        return query
    words = tokenize(query)
    extra: list[str] = []
    for sequence, cluster in glossary.items():
        if _contains(words, sequence):
            extra.extend(
                term
                for term in cluster
                if term not in extra and not (tokenize(term) and _contains(words, tuple(tokenize(term))))
            )
    if additions is not None:
        additions.extend(Addition(term, "project") for term in extra)
    if external:
        owners: dict[tuple[str, ...], set[str]] = {}
        for item in external:
            for spelling in item.spellings:
                trigger = tuple(tokenize(spelling.text))
                if trigger and trigger not in glossary and _contains(words, trigger):
                    owners.setdefault(trigger, set()).add(item.address)
        matches = {next(iter(group)) for group in owners.values() if len(group) == 1}
        seen = {tuple(tokenize(term)) for term in extra}
        for item in sorted(external, key=lambda item: item.address):
            if item.address not in matches:
                continue
            for spelling in sorted(item.spellings, key=lambda row: (row.line, row.column)):
                tokens = tuple(tokenize(spelling.text))
                if tokens and tokens not in seen and not _contains(words, tokens):
                    extra.append(spelling.text)
                    seen.add(tokens)
                    if additions is not None:
                        additions.append(Addition(spelling.text, item.address))
    return " ".join([query, *extra]) if extra else query


def metadata(document: Document) -> str:
    """What the dense ranking embeds: the ID and the English ``summary``, or the ID alone without a summary.

    Titles and bodies may be written in any language and go to the lexical ranking only: an English embedding model
    gains nothing from other scripts and loses precision when they dilute the vector. The ID's slug is English by
    convention, so it carries meaning even when a document has no summary.
    """
    return f"{document.id}\n{document.summary}" if document.summary else document.id


def _pin_reason(document: Document, wanted: str) -> str | None:
    """First exact match for a trimmed, casefolded original. Shared anchor names never pin."""
    if wanted == document.id.casefold():
        return "id"
    if any(wanted == alias.casefold() for alias in document.aliases):
        return "alias"
    if wanted == document.path.casefold():
        return "path"
    name = document.path.rsplit("/", 1)[-1]
    row = definition(document.kind)
    if wanted == name.casefold() and not (row.bundled and name == row.layout_anchor):
        return "filename"
    return None


def _body(root: Path, document: Document) -> str:
    try:
        return parse((root / document.path).read_text(encoding="utf-8")).body
    except (OSError, UnicodeDecodeError, FrontmatterError):
        return ""


def _validate_queries(query: str, extra_queries: Sequence[str]) -> None:
    if isinstance(extra_queries, str):
        raise ValueError("extra_queries must be a sequence of queries, not a string")
    for ordinal, member in enumerate((query, *extra_queries), start=1):
        if not isinstance(member, str) or not member.strip():
            raise ValueError(f"query {ordinal} must be a nonblank string")


def _prepare_queries(
    query: str, extra_queries: Sequence[str], glossary: dict[tuple[str, ...], list[str]], external: Sequence[Sense]
) -> tuple[QueryMember, ...]:
    expansions: dict[str, tuple[str, tuple[Addition, ...]]] = {}
    votes: dict[str, int] = {}
    members = []
    for ordinal, original in enumerate((query, *extra_queries), start=1):
        spelling = original.strip() if extra_queries else original
        if spelling not in expansions:
            additions: list[Addition] = []
            prepared = expand_query(spelling, glossary, external=external, additions=additions)
            expansions[spelling] = prepared, tuple(additions)
        expanded, origins = expansions[spelling]
        members.append(QueryMember(original, expanded, votes.setdefault(expanded, ordinal), origins))
    return tuple(members)


def _rankable(item: Sense) -> SearchDocument:
    """Each selected page or entry has one vector, with translations only in lexical fields."""
    if item.document.knowledge_type == "glossary":
        dense = (item.spellings[0], item.meaning)
        lexical = (row for row in item.body if row.line != item.meaning.line)
    else:
        dense = (item.meaning, *item.situations)
        body_lines = {row.line for row in item.body}
        lexical = iter((*(spelling for spelling in item.spellings if spelling.line not in body_lines), *item.body))
    return SearchDocument(item.address, "\n".join(row.text for row in dense), "\n".join(row.text for row in lexical))


def _source_match(
    item: Sense, members: Sequence[QueryMember], contributions: Sequence[SearchContribution], mode: SearchMode
) -> SourceMatch:
    entry = item.document.knowledge_type == "glossary"
    fields = (
        ("situation", item.situations),
        ("spelling", item.spellings),
        ("definition" if entry else "summary", (item.meaning,)),
        ("body", item.body),
    )
    source = SourceMatch(
        item.address, item.document.topic, "metadata", item.line if entry else item.meaning.line, "dense"
    )
    if mode is SearchMode.DENSE:
        return source
    best: tuple[int, int, int, int, int] | None = None
    for contribution in contributions:
        member = members[contribution.ordinal - 1]
        original = tuple(tokenize(member.query))
        expanded = set(tokenize(member.expanded))
        for priority, (section, passages) in enumerate(fields):
            for passage in passages:
                words = tokenize(passage.text)
                count = len(expanded.intersection(words))
                if not count:
                    continue
                exact = bool(original) and _contains(words, original)
                order = (int(exact), 0 if exact else count, -contribution.ordinal, -priority, -passage.line)
                if best is None or order > best:
                    best = order
                    source = SourceMatch(
                        item.address, item.document.topic, section, passage.line, "phrase" if exact else "words"
                    )
    return source


def _knowledge_pins(
    index: DocumentIndex, candidates: Sequence[Document], addresses: dict[str, Sense], original: str
) -> dict[str, str]:
    """Resolve the parent globally. A fragment is an exact, case-sensitive key."""
    parent, fragment, key = original.strip().partition("#")
    wanted = parent.casefold()
    matches = {}
    for document in candidates:
        reason = _pin_reason(document, wanted)
        if not reason:
            continue
        if reason == "alias":
            alias = next(alias for alias in document.aliases if alias.casefold() == wanted)
            if index.resolve(alias) is not document:
                continue
        if fragment:
            address = f"{document.id}#{key}"
            if reason in {"alias", "id"} and address in addresses:
                matches[address] = reason
        else:
            matches[document.id] = reason
    return matches


def search_documents(
    index: DocumentIndex,
    query: str,
    *,
    extra_queries: Sequence[str] = (),
    kinds: Collection[Kind] = (),
    history: bool = False,
    mode: SearchMode = SearchMode.AUTO,
    limit: int = DEFAULT_LIMIT,
    min_similarity: float = DEFAULT_MIN_SIMILARITY,
    accept: Callable[[Document], bool] | None = None,
    glossary_paths: Sequence[str] | None = None,
    topic: str | None = None,
) -> SpecSearchResult:
    """Rank the documents of ``index`` for ``query`` under the document search policy; ``limit`` ``0`` returns all.

    ``extra_queries`` contribute independent rankings. ``accept`` narrows candidates (a namespace selection).
    """
    _validate_queries(query, extra_queries)
    knowledge_only = set(kinds) == {Kind.KNOWLEDGE}
    check_topic(topic, knowledge_only=knowledge_only)
    candidates = [
        document
        for document in index.documents
        if (not kinds or document.kind in kinds)
        and (topic is None or document.topic == topic)
        and (history or not index.is_browsing_historical(document))
        and (accept is None or accept(document))
    ]
    warnings: list[DocumentInvalidWarning] = []
    selected = senses(index, candidates, warnings) if knowledge_only else []
    addresses = {item.address: item for item in selected}
    members = _prepare_queries(query, extra_queries, load_glossary(index.root, glossary_paths), selected)
    votes = [member for ordinal, member in enumerate(members, start=1) if member.vote == ordinal]
    pins: dict[str, list[Pin]] = {}
    for ordinal, member in enumerate(members, start=1):
        if knowledge_only:
            for address, reason in _knowledge_pins(index, candidates, addresses, member.query).items():
                pins.setdefault(address, []).append(Pin(ordinal, reason))
        else:
            wanted = member.query.strip().casefold()
            for document in candidates:
                if reason := _pin_reason(document, wanted):
                    pins.setdefault(document.path, []).append(Pin(ordinal, reason))
    if knowledge_only:
        documents = {doc.id: doc for doc in candidates}
        documents.update({item.address: item.document for item in selected})
        rankable = [_rankable(item) for item in selected]
    else:
        documents = {doc.path: doc for doc in candidates}
        rankable = [
            SearchDocument(doc.path, metadata(doc), "\n".join([doc.title, doc.area, _body(index.root, doc)]))
            for doc in candidates
        ]
    expansions = [member.expanded for member in votes]
    ranking = SearchIndex(rankable, hybrid_boost=PassageRanking(rankable, expansions, knowledge=knowledge_only))
    result = ranking.search_many(expansions, mode=mode, min_similarity=min_similarity)
    ranked = {hit.id: hit for hit in result.hits}
    keys = sorted(pins, key=lambda key: (pins[key][0].ordinal, documents[key].path, key))
    keys.extend(key for key in ranked if key not in pins)
    hits = []
    for key in keys[:limit] if limit else keys:
        hit = ranked.get(key)
        score = hit.score if hit and key not in pins else None
        contributions = tuple(
            SearchContribution(votes[item.ordinal - 1].vote, item.rank) for item in (hit.contributions if hit else ())
        )
        document = documents[key]
        source = None
        if knowledge_only:
            if key in pins:
                line = addresses[key].line if key in addresses else declaration_line(index, document)
                source = SourceMatch(key, document.topic, "address", line, pins[key][0].reason)
            else:
                source = _source_match(addresses[key], members, contributions, result.mode)
        hits.append(SpecHit(document, score, key in pins, contributions, tuple(pins.get(key, ())), source))
    return SpecSearchResult(query, members[0].expanded, result.mode, hits, members, tuple(warnings))


class SearchDocumentsUseCase(BaseUseCase):
    """SearchDocuments execution boundary."""

    def execute(
        self,
        root: Path,
        query: str,
        kinds: tuple[str, ...],
        namespace: str | None,
        all_namespaces: bool,
        history: bool,
        mode: str,
        limit: int,
        min_similarity: float,
        *,
        extra_queries: Sequence[str] = (),
        topic: str | None = None,
    ) -> tuple[SpecSearchResult, Sequence[AdvisoryError], NamespaceScope]:
        _validate_queries(query, extra_queries)
        with read_only_index(Kind.KNOWLEDGE in kinds):
            if extra_queries:
                index = DocumentIndex.load(root, read=lambda path: path.read_text(encoding="utf-8"))
            else:
                index = DocumentIndex.load(root)
            with index.problems_on_refusal():
                scope = NamespaceScope.of(index, namespace, all_namespaces)
                result = search_documents(
                    index,
                    query,
                    extra_queries=extra_queries,
                    topic=topic,
                    kinds={Kind(kind) for kind in kinds},
                    history=history,
                    mode=SearchMode(mode),
                    limit=limit,
                    min_similarity=min_similarity,
                    accept=scope.accepts,
                    glossary_paths=[
                        GLOSSARY_PATH,
                        *(
                            f"{item.docs}/{GROUPED['steering']}/glossary.yaml"
                            for item in sorted(scope.namespaces, key=lambda item: item.name)
                            if scope.selection.matches(item.name)
                        ),
                    ],
                )
                return result, [*index.problems, *result.warnings], scope
