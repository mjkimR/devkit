"""Read a model and its document from the working tree, and write its run record."""

from __future__ import annotations

from pathlib import Path

from devkit_core.core import FrontmatterError
from devkit_core.core.files import atomic_write_text
from devkit_core.core.git import GitError, run_git

from devkit_docs.features.documents import DocumentIndex, parse_document
from devkit_docs.features.invariant_models.models.record import RunRecord, render_record
from devkit_docs.features.invariant_models.models.source import RECORD, ModelSource, is_model_file, model_directory


class ModelUnreadableError(OSError):
    """The document or a file of its model cannot be read any more."""


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def load_index(root: Path) -> DocumentIndex:
    """The document index of ``root``. The reader of its own keeps the load from writing the parse memo: a model check
    writes nothing but the run record into the workspace."""
    return DocumentIndex.load(root, read=_read_text)


def has_model(root: Path, document_path: str) -> bool:
    """Whether the document at ``document_path`` has a real ``model`` directory, none of its parents a link."""
    directory = root.resolve() / model_directory(document_path)
    return directory.is_dir() and directory.resolve() == directory


def _ignored(root: Path, directory: str) -> frozenset[str]:
    """The untracked files of ``directory`` that Git ignores, such as a trace module of a run by hand. A rules run does
    not see them, so they are no part of the model here either. Outside a Git work tree there are none."""
    try:
        listed = run_git(root, "ls-files", "-z", "--others", "--ignored", "--exclude-standard", "--", directory)
    except GitError:
        return frozenset()
    return frozenset(name.rsplit("/", 1)[-1] for name in listed.decode("utf-8", errors="surrogateescape").split("\0"))


def load_source(root: Path, document_path: str) -> ModelSource:
    """The document at ``document_path`` and the files of its model as they are now; ``ModelUnreadableError`` when one
    cannot be read."""
    directory = model_directory(document_path)
    files: dict[str, bytes] = {}
    links: set[str] = set()
    try:
        # Decoded from the bytes: universal newlines would shift the offsets of the references.
        text = (root / document_path).read_bytes().decode("utf-8")
        document = parse_document(document_path, text)
        ignored = _ignored(root, directory)
        for entry in sorted((root / directory).iterdir()):
            if not is_model_file(entry.name) or entry.name in ignored:
                continue
            if entry.is_symlink():
                links.add(entry.name)
            elif entry.is_file():
                files[entry.name] = entry.read_bytes()
    except (OSError, UnicodeDecodeError, FrontmatterError) as exc:
        raise ModelUnreadableError(f"cannot read the model of {document_path}: {exc}") from exc
    if document is None:
        raise ModelUnreadableError(f"{document_path} declares no document ID any more")
    return ModelSource(document, text, directory, files, frozenset(links))


def write_run_record(root: Path, directory: str, record: RunRecord) -> str:
    """Replace the run record in the model ``directory`` atomically; its workspace-relative path."""
    path = f"{directory}/{RECORD}"
    atomic_write_text(root / path, render_record(record))
    return path
