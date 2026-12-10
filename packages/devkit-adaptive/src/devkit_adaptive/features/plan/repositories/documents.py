"""Read which changed paths are indexed documents, through the devkit-docs document index."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

from devkit.advisory import AdvisoryError
from devkit_docs.features.documents import DocumentIndex
from devkit_docs.features.documents.repositories.index import in_remark_store, in_source_directory, is_document_file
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


def document_candidate(path: str) -> bool:
    """Whether the literal workspace-relative ``path`` names a file the document index would read: a document file
    name in ``docs/`` or ``specs/``, outside hidden directories and remark stores."""
    return is_document_file(path.rsplit("/", 1)[-1]) and in_source_directory(path) and not in_remark_store(path)


def deleted_documents(root: Path, paths: Sequence[str]) -> frozenset[str]:
    """The ``paths`` (literal, workspace-relative) absent from the worktree at ``root`` that name document
    candidates: a removed document, which no index can read any longer."""
    base = root.resolve()
    return frozenset(path for path in paths if document_candidate(path) and not (base / path).exists())


def indexed_documents(root: Path, paths: Sequence[str]) -> frozenset[str]:
    """The ``paths`` (literal, workspace-relative) that are documents of the index at ``root``, plus the deleted
    document candidates (``deleted_documents``): only the existing files are read, and the parse memo is not
    written."""
    base = root.resolve()
    deleted = deleted_documents(base, paths)
    files = [base / path for path in paths if (base / path).is_file()]
    if not files:
        return deleted
    return deleted | frozenset(document.path for document in DocumentIndex.load(base, files=files).documents)
