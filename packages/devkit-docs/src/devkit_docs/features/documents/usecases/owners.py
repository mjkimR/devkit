"""Entrypoint owners: the current documents whose frontmatter ``entrypoints`` overlap workspace-relative paths."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path

from devkit.advisory import AdvisoryError
from devkit_core.base.usecase import BaseUseCase

from devkit_docs.features.documents import Document, DocumentIndex
from devkit_docs.utils.paths import normalize, overlaps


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
        # Imported here: ``browse`` imports ``covers_path`` from this module for ``list --file``.
        from devkit_docs.features.documents.usecases.browse import NamespaceScope, list_order

        index = DocumentIndex.load(root)
        scope = NamespaceScope.of(index, namespace, all_namespaces)
        current = sorted(
            (
                document
                for document in index.documents
                if scope.accepts(document) and not index.is_browsing_historical(document)
            ),
            key=list_order,
        )
        owners = {path: [document for document in current if covers_path(document, path)] for path in requested}
        uncovered = [path for path, documents in owners.items() if not documents]
        return OwnersResult(owners, uncovered, list(index.problems))
