"""Read which changed paths are indexed documents, through the devkit-docs document index."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

from devkit.advisory import AdvisoryError
from devkit_docs.features.documents import DocumentIndex
from devkit_docs.utils.paths import normalize


def literal_paths(paths: Sequence[str]) -> list[str]:
    """The ``paths`` that are literal workspace-relative paths in normalized form; a path with a glob or drive
    character in its name is no such path, and no ``entrypoints`` value can name it."""
    result = []
    for path in paths:
        try:
            if normalize(path) == path:
                result.append(path)
        except AdvisoryError:
            continue
    return result


def indexed_documents(root: Path, paths: Sequence[str]) -> frozenset[str]:
    """The ``paths`` (literal, workspace-relative) that are documents of the index at ``root``: only those existing
    files are read, and the parse memo is not written."""
    base = root.resolve()
    files = [base / path for path in paths if (base / path).is_file()]
    if not files:
        return frozenset()
    return frozenset(document.path for document in DocumentIndex.load(base, files=files).documents)
