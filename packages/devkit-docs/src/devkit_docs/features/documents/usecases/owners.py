"""Entrypoint owners: the current documents whose frontmatter ``entrypoints`` overlap workspace-relative paths.

The namespace scope and the ``list`` order live here, below ``browse``, which calls ``EntrypointOwnersUseCase`` for
the ``--file`` filter of ``list``."""

from __future__ import annotations

from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass, field
from pathlib import Path

from devkit.advisory import AdvisoryError
from devkit_core.base.usecase import BaseUseCase

from devkit_docs.base.errors import DocumentInvalidWarning
from devkit_docs.base.layout import anchor_of
from devkit_docs.features.documents import Document, DocumentIndex, Kind
from devkit_docs.features.documents.models.model import is_unit_anchor
from devkit_docs.features.documents.models.namespace import Namespace
from devkit_docs.features.documents.repositories.config import read_docs_config
from devkit_docs.features.documents.repositories.index import ScanWarning
from devkit_docs.features.documents.services.namespaces import Selection, namespace_resolver, select
from devkit_docs.utils.paths import covers, normalize, overlaps

_KIND_ORDER = {kind: position for position, kind in enumerate(Kind)}

# Feedback ``severity`` values from the most to the least urgent; any other value, or none, ranks after them.
SEVERITY_ORDER = ("critical", "blocked", "workaround", "noise")


@dataclass(frozen=True)
class NamespaceScope:
    """The namespaces of the workspace and the selection a browsing command applies."""

    namespaces: tuple[Namespace, ...]
    selection: Selection
    namespace_of: Callable[[Document], str]

    @classmethod
    def of(
        cls, index: DocumentIndex, name: str | None, every: bool, *, namespaces: tuple[Namespace, ...] | None = None
    ) -> NamespaceScope:
        if namespaces is None:
            namespaces = read_docs_config(index.root).namespaces
        selection = select(namespaces, index.root, Path.cwd(), name, every)
        return cls(namespaces, selection, namespace_resolver(index, namespaces))

    def accepts(self, document: Document) -> bool:
        return self.selection.matches(self.namespace_of(document))

    def problems(self, index: DocumentIndex) -> list[DocumentInvalidWarning]:
        """Exclude scan failures confined to another package, including its readable bundles."""
        if self.selection.name is None or not any(isinstance(issue, ScanWarning) for issue in index.problems):
            return index.problems
        hidden_roots = [ns.docs for ns in self.namespaces if not self.selection.matches(ns.name)]
        hidden_anchors = {doc.path for doc in index.documents if is_unit_anchor(doc) and not self.accepts(doc)}
        result = []
        for issue in index.problems:
            if isinstance(issue, ScanWarning):
                path = issue.target_files[0]
                if anchor_of(path) in hidden_anchors or any(covers(root, path) for root in hidden_roots):
                    continue
            result.append(issue)
        return result

    def fields(self, document: Document) -> dict[str, str]:
        """``namespace=`` for text output, only in a workspace that has namespaces."""
        return {"namespace": self.namespace_of(document)} if self.namespaces else {}

    @staticmethod
    def args(name: str | None, every: bool) -> list[str]:
        return ["--namespace", name] if name is not None else ["--all-namespaces"] if every else []


def _severity_rank(document: Document) -> int:
    """The position of a feedback document's ``severity`` in ``SEVERITY_ORDER``; ``0`` for other kinds."""
    if document.kind is not Kind.FEEDBACK:
        return 0
    value = document.frontmatter.get("severity")
    severity = str(value).strip().lower() if value is not None and not isinstance(value, (list, dict)) else ""
    return SEVERITY_ORDER.index(severity) if severity in SEVERITY_ORDER else len(SEVERITY_ORDER)


def list_order(document: Document) -> tuple[int, int, str, str]:
    """The sort key of ``list``: kind order, feedback ``severity`` rank, ID, path."""
    return (_KIND_ORDER[document.kind], _severity_rank(document), document.id, document.path)


def covers_path(document: Document, path: str) -> bool:
    """Whether one of the document's ``entrypoints`` is ``path``, under it, or a directory containing it (whole path
    segments, case-sensitive); the overlap rule of ``devkit docs list --file``."""
    entrypoints = document.frontmatter.get("entrypoints")
    if not isinstance(entrypoints, list):
        return False
    return any(isinstance(entry, str) and overlaps(entry, path) for entry in entrypoints)


@dataclass(frozen=True)
class OwnersResult:
    """``owners`` maps every requested path, in request order, to the documents covering it in ``list`` order;
    ``uncovered`` lists the requested paths no document covers, in request order; ``notices`` the index problems."""

    owners: dict[str, list[Document]]
    uncovered: list[str]
    notices: list[AdvisoryError] = field(default_factory=list)


class EntrypointOwnersUseCase(BaseUseCase):
    """EntrypointOwners execution boundary: the current non-historical documents of the selected namespaces (the
    default selection of ``list``) whose ``entrypoints`` overlap each path. A path that is no literal
    workspace-relative path raises ``EntrypointsPathError`` before any document is read."""

    def execute(
        self,
        root: Path,
        paths: Sequence[str],
        namespace: str | None = None,
        all_namespaces: bool = False,
    ) -> OwnersResult:
        requested = list(dict.fromkeys(paths))
        for path in requested:
            normalize(path)
        index = DocumentIndex.load(root)
        owners = self.select(index, NamespaceScope.of(index, namespace, all_namespaces), requested)
        uncovered = [path for path, documents in owners.items() if not documents]
        return OwnersResult(owners, uncovered, list(index.problems))

    @staticmethod
    def select(
        index: DocumentIndex, scope: NamespaceScope, paths: Iterable[str], historical: bool = False
    ) -> dict[str, list[Document]]:
        """Each of ``paths`` (already validated) mapped to the documents of ``index`` in ``scope`` covering it, in
        ``list`` order. Historical documents are left out unless ``historical``: ``list --file`` passes it so that its
        ``--history`` and ``--status`` options decide their visibility as for every other filter."""
        documents = sorted(
            (
                document
                for document in index.documents
                if scope.accepts(document) and (historical or not index.is_browsing_historical(document))
            ),
            key=list_order,
        )
        return {path: [document for document in documents if covers_path(document, path)] for path in paths}
