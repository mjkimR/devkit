"""Read project files without following links and create absent core entry points exclusively."""

from __future__ import annotations

import json
import os
import re
import stat
from collections.abc import Iterator
from contextlib import ExitStack, contextmanager
from pathlib import Path

from devkit_core.core.files import atomic_write_bytes
from devkit_dist.features.project.models.strict_json import strict_json_loads

from devkit_docs.base.errors import DocsError

LEDGER = ".devkit/docs-skeleton.json"


class SkeletonError(DocsError):
    code = "DOCS_SKELETON_UNAVAILABLE"
    input_error = True
    fix = "Check permissions and restore regular files at the reported paths before retrying"


@contextmanager
def _parent(root: Path, path: str) -> Iterator[int]:
    with ExitStack() as stack:
        fd = None
        for part in (str(root), *Path(path).parts[:-1]):
            fd = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
            stack.callback(os.close, fd)
        assert fd is not None
        yield fd


def read_file(root: Path, path: str) -> bytes | None:
    """Only ENOENT means absent. Report links, devices and directories as occupied."""
    try:
        with _parent(root, path) as directory:
            name = Path(path).name
            if not stat.S_ISREG(os.stat(name, dir_fd=directory, follow_symlinks=False).st_mode):
                raise OSError(f"{path} is not a regular file")
            fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
            with os.fdopen(fd, "rb") as stream:
                return stream.read()
    except FileNotFoundError:
        return None


def create_file(root: Path, path: str, seed: bytes) -> None:
    """A populated core area already has a parent directory."""
    with _parent(root, path) as directory:
        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
        fd = os.open(Path(path).name, flags, dir_fd=directory)
        with os.fdopen(fd, "wb") as stream:
            stream.write(seed)


def document_files(root: Path) -> set[str]:
    files: set[str] = set()
    if (root / "docs").is_symlink() or not (root / "docs").is_dir():
        return files
    for folder, _, names, fd in os.fwalk(root / "docs", follow_symlinks=False):
        for name in names:
            if stat.S_ISREG(os.stat(name, dir_fd=fd, follow_symlinks=False).st_mode):
                files.add((Path(folder) / name).relative_to(root).as_posix())
    return files


def read_ledger(root: Path) -> dict[str, str]:
    raw = read_file(root, LEDGER)
    if raw is None:
        return {}
    try:
        data = strict_json_loads(raw, reject_constants=True)
        if isinstance(data, dict) and all(
            isinstance(value, str) and re.fullmatch("[0-9a-f]{64}", value) for value in data.values()
        ):
            return data
    except (ValueError, RecursionError):
        pass
    raise SkeletonError(f"{LEDGER} must map paths to SHA-256 digests", target_files=[LEDGER])


def save_ledger(root: Path, data: dict[str, str]) -> None:
    atomic_write_bytes(root / LEDGER, (json.dumps(data, sort_keys=True, indent=2) + "\n").encode())
