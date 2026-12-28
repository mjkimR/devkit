"""Document search: devkit's ranking (``devkit_dist.features.search``) with the document search policy.

The policy on top of the generic ranking:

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

from devkit_docs.base.errors import GlossaryInvalidError
from devkit_docs.features.documents import Document, DocumentIndex, Kind, definition
from devkit_docs.features.documents.repositories.index import read_only_index
from devkit_docs.features.documents.usecases.browse import NamespaceScope

GLOSSARY_PATH = f"docs/{GROUPED['steering']}/glossary.yaml"
DEFAULT_LIMIT = 10
# The similarity floor of devkit's playbook search: keeps the hybrid gain, drops the long tail.
DEFAULT_MIN_SIMILARITY = 0.35


@dataclass(frozen=True)
class QueryMember:
    """Original input, prepared ranking text and the first ordinal for that text."""

    query: str
    expanded: str
    vote: int


@dataclass(frozen=True)
class Pin:
    ordinal: int
    reason: str


@dataclass(frozen=True)
class SpecHit:
    """A ranked document; ``score`` is ``None`` for a pinned exact match."""

    document: Document
    score: float | None
    pinned: bool
    contributions: tuple[SearchContribution, ...]
    pins: tuple[Pin, ...]


@dataclass(frozen=True)
class SpecSearchResult:
    query: str
    expanded: str
    mode: SearchMode
    hits: list[SpecHit]
    queries: tuple[QueryMember, ...]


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


def expand_query(query: str, glossary: dict[tuple[str, ...], list[str]]) -> str:
    """``query`` followed by the synonym clusters of the glossary terms it contains.

    Terms and query are compared as devkit's ``tokenize`` words, so ``Work_Scope`` matches the term ``work-scope``
    and ``cafe`` the term ``café``; a term of several words matches them consecutively.
    """
    if not glossary:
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
    query: str, extra_queries: Sequence[str], glossary: dict[tuple[str, ...], list[str]]
) -> tuple[QueryMember, ...]:
    expansions: dict[str, str] = {}
    votes: dict[str, int] = {}
    members = []
    for ordinal, original in enumerate((query, *extra_queries), start=1):
        spelling = original.strip() if extra_queries else original
        if spelling not in expansions:
            expansions[spelling] = expand_query(spelling, glossary)
        expanded = expansions[spelling]
        members.append(QueryMember(original, expanded, votes.setdefault(expanded, ordinal)))
    return tuple(members)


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
) -> SpecSearchResult:
    """Rank the documents of ``index`` for ``query`` under the document search policy; ``limit`` ``0`` returns all.

    ``extra_queries`` contribute independent rankings. ``accept`` narrows candidates (a namespace selection).
    """
    _validate_queries(query, extra_queries)
    candidates = [
        document
        for document in index.documents
        if (not kinds or document.kind in kinds)
        and (history or not index.is_browsing_historical(document))
        and (accept is None or accept(document))
    ]
    members = _prepare_queries(query, extra_queries, load_glossary(index.root, glossary_paths))
    votes = [member for ordinal, member in enumerate(members, start=1) if member.vote == ordinal]
    pins: dict[str, list[Pin]] = {}
    for ordinal, member in enumerate(members, start=1):
        wanted = member.query.strip().casefold()
        for document in candidates:
            if reason := _pin_reason(document, wanted):
                pins.setdefault(document.path, []).append(Pin(ordinal, reason))
    ranking = SearchIndex(
        [
            SearchDocument(
                document.path,
                metadata(document),
                "\n".join([document.title, document.area, _body(index.root, document)]),
            )
            for document in candidates
        ]
    )
    result = ranking.search_many([member.expanded for member in votes], mode=mode, min_similarity=min_similarity)
    by_path = {document.path: document for document in candidates}
    ranked = {hit.id: hit for hit in result.hits}
    paths = sorted(pins, key=lambda path: (pins[path][0].ordinal, path))
    paths.extend(path for path in ranked if path not in pins)
    hits = []
    for path in paths[:limit] if limit else paths:
        hit = ranked.get(path)
        score = hit.score if hit and path not in pins else None
        contributions = tuple(
            SearchContribution(votes[item.ordinal - 1].vote, item.rank) for item in (hit.contributions if hit else ())
        )
        hits.append(SpecHit(by_path[path], score, path in pins, contributions, tuple(pins.get(path, ()))))
    return SpecSearchResult(query, members[0].expanded, result.mode, hits, members)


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
    ) -> tuple[SpecSearchResult, Sequence[AdvisoryError], NamespaceScope]:
        _validate_queries(query, extra_queries)
        with read_only_index(Kind.KNOWLEDGE in kinds):
            if extra_queries:
                index = DocumentIndex.load(root, read=lambda path: path.read_text(encoding="utf-8"))
            else:
                index = DocumentIndex.load(root)
        scope = NamespaceScope.of(index, namespace, all_namespaces)
        result = search_documents(
            index,
            query,
            extra_queries=extra_queries,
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
        return result, index.problems, scope
