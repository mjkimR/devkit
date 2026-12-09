"""The remark store: docs roots, the scan of their ``remarks/`` directories, anchor files and locked writes.

The docs roots are ``docs/`` (namespace ``global``) and the docs root of each registered namespace
(``docs/packages/<name>/``). Every ``*.md`` file under ``<docs-root>/remarks/`` other than ``README.md`` is read: one
directly in a lower-cased safe area directory is parsed as a remark, any other is invalid. Writes go through
``devkit_core.core.files.atomic_write_text`` while ``remarks_lock`` holds ``.devkit/transient/docs/remarks.lock``.
Nothing here deletes a file, writes outside a remark path or reads Git.
"""

from __future__ import annotations

import os
import posixpath
import stat
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path

from devkit_core.core.files import atomic_write_text
from devkit_core.core.locks import file_lock

from devkit_docs.features.documents.models.namespace import GLOBAL
from devkit_docs.features.documents.repositories.config import read_docs_config
from devkit_docs.features.remarks.models.remark import (
    README,
    REMARKS_DIR,
    SUFFIX,
    Remark,
    RemarkFormatError,
    area_directory,
    has_control_character,
    parse_remark,
)

LOCK = ".devkit/transient/docs/remarks.lock"
LOCK_TIMEOUT = 10.0
_GIT = ".git"
_TRANSIENT = (".devkit", "transient")
_ENV = ".env"
_INVALID_PATH = "is not a valid path"


@dataclass(frozen=True)
class DocsRoot:
    """A remark docs root: its workspace-relative ``path`` and the ``namespace`` its remarks belong to."""

    path: str
    namespace: str

    @property
    def remarks(self) -> str:
        return f"{self.path}/{REMARKS_DIR}"


@dataclass(frozen=True)
class InvalidFile:
    """A file under a ``remarks/`` directory that is no valid remark: its path, namespace, reason, its area directory
    (``None`` when it is not directly in one) and its stem."""

    path: str
    namespace: str
    reason: str
    area: str | None

    @property
    def stem(self) -> str:
        return self.path.rsplit("/", 1)[-1].removesuffix(SUFFIX)


@dataclass
class Scan:
    """The valid remarks and the invalid files of the scanned docs roots, each in path order."""

    remarks: list[Remark] = field(default_factory=list)
    invalid: list[InvalidFile] = field(default_factory=list)


def docs_roots(root: Path) -> list[DocsRoot]:
    """``docs`` and every registered namespace's docs root, in configuration order."""
    namespaces = read_docs_config(root).namespaces
    return [DocsRoot("docs", GLOBAL), *(DocsRoot(namespace.docs, namespace.name) for namespace in namespaces)]


def _candidates(root: Path, docs_root: DocsRoot) -> Iterator[str]:
    base = root / docs_root.remarks
    if base.is_symlink() or not base.is_dir():
        return
    for directory, subdirectories, names in os.walk(base):
        subdirectories.sort()
        relative = Path(directory).relative_to(root).as_posix()
        for name in sorted(names):
            if name.endswith(SUFFIX) and name != README:
                yield f"{relative}/{name}"


def _read(root: Path, relative: str, docs_root: DocsRoot) -> Remark | InvalidFile:
    depth = relative.removeprefix(f"{docs_root.remarks}/").count("/")
    area = relative.split("/")[-2] if depth == 1 else None
    if area is None:
        return InvalidFile(relative, docs_root.namespace, "not directly in an area directory remarks/<area>/", None)
    if area_directory(area) != area:
        return InvalidFile(relative, docs_root.namespace, "not in a lower-cased safe area directory", area)
    path = root / relative
    try:
        if not stat.S_ISREG(path.lstat().st_mode):
            return InvalidFile(relative, docs_root.namespace, "not a regular file", area)
        text = path.read_bytes().decode("utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return InvalidFile(relative, docs_root.namespace, f"unreadable: {exc}", area)
    try:
        return parse_remark(relative, text, docs_root.namespace)
    except RemarkFormatError as exc:
        return InvalidFile(relative, docs_root.namespace, str(exc), area)


def scan(root: Path, roots: list[DocsRoot]) -> Scan:
    """Read every remark candidate under the ``remarks/`` directory of each of ``roots``."""
    found = Scan()
    for docs_root in roots:
        for relative in _candidates(root, docs_root):
            item = _read(root, relative, docs_root)
            (found.invalid if isinstance(item, InvalidFile) else found.remarks).append(item)  # type: ignore[arg-type]
    found.remarks.sort(key=lambda remark: remark.path)
    found.invalid.sort(key=lambda invalid: invalid.path)
    return found


def _refused(parts: tuple[str, ...]) -> str | None:
    """Why the path of ``parts`` is no anchor, its segments compared case-folded; ``None`` when it may be one."""
    folded = tuple(part.casefold() for part in parts)
    if _GIT in folded:
        return "is under .git/"
    if folded[:2] == _TRANSIENT:
        return "is under .devkit/transient/"
    if folded and (folded[-1] == _ENV or folded[-1].startswith(f"{_ENV}.")):
        return "is named .env or .env.*"
    return None


def _under_root(workspace: Path, given: str) -> str | None:
    """The workspace-relative POSIX form of the absolute ``given`` when it lies lexically under a path that resolves
    to ``workspace`` (the workspace root itself or a link to it), the topmost such ancestor taken; else ``None``."""
    path = Path(os.path.normpath(given))
    for ancestor in reversed(path.parents):
        try:
            same = ancestor.resolve() == workspace
        except (OSError, RuntimeError, ValueError):
            continue
        if same:
            return path.relative_to(ancestor).as_posix()
    return None


def check_anchor(root: Path, given: str) -> tuple[str, str | None]:
    """The stored form of the anchor ``given`` (its normalized workspace-relative POSIX path) and the reason it is no
    valid anchor (``None`` when it is one): it must exist, resolve (links followed) to a regular file inside the
    workspace, lie under neither ``.git/`` nor ``.devkit/transient/`` and not be named ``.env`` or ``.env.*``."""
    if not given.strip():
        return given, "is empty"
    if has_control_character(given):
        return given, f"{_INVALID_PATH}: it holds a control character"
    workspace = root.resolve()
    lexical = _under_root(workspace, given) if os.path.isabs(given) else None
    candidate = Path(given) if os.path.isabs(given) else workspace / given
    normalized = posixpath.normpath(lexical or Path(os.path.relpath(candidate, workspace)).as_posix())
    if normalized == ".." or normalized.startswith("../") or normalized == ".":
        return normalized, "is outside the workspace"
    refused = _refused(tuple(normalized.split("/")))
    if refused:
        return normalized, refused
    try:
        resolved = (workspace / normalized).resolve(strict=True)
    except (OSError, RuntimeError):
        return normalized, "does not exist"
    except ValueError:
        return normalized, _INVALID_PATH
    try:
        inside = resolved.relative_to(workspace)
    except ValueError:
        return normalized, "resolves outside the workspace"
    refused = _refused(inside.parts)
    if refused:
        return normalized, f"resolves to {inside.as_posix()}, which {refused}"
    try:
        regular = stat.S_ISREG(resolved.stat().st_mode)
    except OSError:
        return normalized, "does not exist"
    except ValueError:
        return normalized, _INVALID_PATH
    return normalized, None if regular else "is not a regular file"


def anchor_bytes(root: Path, path: str) -> bytes | None:
    """The content of the valid anchor ``path`` (``check_anchor``), else ``None`` (missing, invalid or unreadable)."""
    normalized, problem = check_anchor(root, path)
    if problem is not None:
        return None
    try:
        return (root.resolve() / normalized).read_bytes()
    except OSError:
        return None


def directory_problem(root: Path, docs_root: str, directory: str) -> tuple[str, str] | None:
    """The first of ``<docs_root>/remarks`` and ``<docs_root>/remarks/<directory>`` that exists as a symbolic link or
    a non-directory, or the area directory as named on disk when its name differs in case from ``directory`` (a
    case-insensitive file system), with why it may not hold a remark write; ``None`` when none applies."""
    for relative in (f"{docs_root}/{REMARKS_DIR}", f"{docs_root}/{REMARKS_DIR}/{directory}"):
        try:
            mode = (root / relative).lstat().st_mode
        except FileNotFoundError:
            return None
        except OSError as exc:
            return relative, f"cannot be inspected: {exc}"
        if stat.S_ISLNK(mode):
            return relative, "is a symbolic link; a remark is written only into a real directory"
        if not stat.S_ISDIR(mode):
            return relative, "exists and is not a directory"
    remarks = root / docs_root / REMARKS_DIR
    try:
        names = os.listdir(remarks)
    except OSError as exc:
        return f"{docs_root}/{REMARKS_DIR}", f"cannot be inspected: {exc}"
    if directory not in names:
        # A case-insensitive file system resolved the area to a directory whose name differs in case.
        found = next((name for name in names if name.casefold() == directory.casefold()), directory)
        return f"{docs_root}/{REMARKS_DIR}/{found}", f"differs in case from the area directory {directory}; rename it"
    return None


@contextmanager
def remarks_lock(root: Path) -> Iterator[None]:
    """Hold the remark write lock ``LOCK`` (its directory created), waiting at most ``LOCK_TIMEOUT`` seconds."""
    lock = root / LOCK
    lock.parent.mkdir(parents=True, exist_ok=True)
    with file_lock(lock, timeout=LOCK_TIMEOUT, what="waiting for the remark write lock"):
        yield


def write_remark(root: Path, path: str, text: str) -> None:
    """Write ``text`` to the workspace-relative remark ``path`` atomically (its directories created)."""
    atomic_write_text(root / path, text)
