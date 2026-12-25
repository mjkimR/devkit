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
from devkit_dist.base.docs_layout import docs_directory
from devkit_dist.features.search import SearchDocument, SearchIndex, SearchMode, tokenize

from devkit_docs.base.errors import GlossaryInvalidError
from devkit_docs.features.documents import Document, DocumentIndex, Kind, definition
from devkit_docs.features.documents.usecases.browse import NamespaceScope

GLOSSARY_PATH = "docs/steering/glossary.yaml"
DEFAULT_LIMIT = 10
# The similarity floor of devkit's playbook search: keeps the hybrid gain, drops the long tail.
DEFAULT_MIN_SIMILARITY = 0.35


@dataclass(frozen=True)
class SpecHit:
    """A ranked document; ``score`` is ``None`` for a pinned exact match."""

    document: Document
    score: float | None
    pinned: bool


@dataclass(frozen=True)
class SpecSearchResult:
    query: str
    expanded: str
    mode: SearchMode
    hits: list[SpecHit]


def load_glossary(root: Path, paths: Sequence[str] | None = None) -> dict[tuple[str, ...], list[str]]:
    """Merge synonym files in the supplied order; missing files contribute no terms.

    The default is the global register. The search use case supplies its registered namespace selection.
    Token collisions union clusters, preserving the first occurrence of each term.
    """
    index: dict[tuple[str, ...], list[str]] = {}
    if paths is None:
        paths = (f"docs/{docs_directory(root / 'docs', 'steering')}/glossary.yaml",)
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


def _matches_exactly(document: Document, query: str) -> bool:
    """The query is the document's ID, one of its aliases, its path or its file name (case-insensitive); a bundle
    anchor's file name is not its own."""
    wanted = query.strip().casefold()
    name = document.path.rsplit("/", 1)[-1]
    row = definition(document.kind)
    own_name = () if row.bundled and name == row.layout_anchor else (name,)
    names = (document.id, *document.aliases, document.path, *own_name)
    return wanted in (name.casefold() for name in names)


def _body(root: Path, document: Document) -> str:
    try:
        return parse((root / document.path).read_text(encoding="utf-8")).body
    except (OSError, UnicodeDecodeError, FrontmatterError):
        return ""


def search_documents(
    index: DocumentIndex,
    query: str,
    *,
    kinds: Collection[Kind] = (),
    history: bool = False,
    mode: SearchMode = SearchMode.AUTO,
    limit: int = DEFAULT_LIMIT,
    min_similarity: float = DEFAULT_MIN_SIMILARITY,
    accept: Callable[[Document], bool] | None = None,
    glossary_paths: Sequence[str] | None = None,
) -> SpecSearchResult:
    """Rank the documents of ``index`` for ``query`` under the document search policy; ``limit`` ``0`` returns all.

    ``accept`` narrows the candidates further (a namespace selection).
    """
    candidates = [
        document
        for document in index.documents
        if (not kinds or document.kind in kinds)
        and (history or not index.is_browsing_historical(document))
        and (accept is None or accept(document))
    ]
    expanded = expand_query(query, load_glossary(index.root, glossary_paths))
    pinned = [document for document in candidates if _matches_exactly(document, query)]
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
    resolved = ranking.resolve_mode(mode)
    by_path = {document.path: document for document in candidates}
    shown = {document.path for document in pinned}
    hits = [SpecHit(document, None, True) for document in pinned]
    for hit in ranking.search(expanded, mode=resolved, min_similarity=min_similarity):
        if hit.id not in shown:
            hits.append(SpecHit(by_path[hit.id], hit.score, False))
    return SpecSearchResult(query, expanded, resolved, hits[:limit] if limit else hits)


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
    ) -> tuple[SpecSearchResult, Sequence[AdvisoryError], NamespaceScope]:
        index = DocumentIndex.load(root)
        scope = NamespaceScope.of(index, namespace, all_namespaces)
        result = search_documents(
            index,
            query,
            kinds={Kind(kind) for kind in kinds},
            history=history,
            mode=SearchMode(mode),
            limit=limit,
            min_similarity=min_similarity,
            accept=scope.accepts,
            glossary_paths=[
                f"docs/{docs_directory(root / 'docs', 'steering')}/glossary.yaml",
                *(
                    f"{item.docs}/{docs_directory(root / item.docs, 'steering')}/glossary.yaml"
                    for item in sorted(scope.namespaces, key=lambda item: item.name)
                    if scope.selection.matches(item.name)
                ),
            ],
        )
        return result, index.problems, scope
