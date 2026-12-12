"""Read Git repository and worktree facts without index refreshes or any write."""

import hashlib
import os
import stat
from pathlib import Path

from devkit_core.core import changed_paths, dirty_paths, run_git_text, worktree_records

from devkit_adaptive.base.errors import WorktreeUnavailable
from devkit_adaptive.utils.git import revision


def worktree_present(root: Path, path: Path) -> Path | None:
    """``path`` resolved when it is a present, non-bare, non-prunable worktree of ``root``'s repository."""
    path = path.resolve()
    record = {item.path.resolve(): item for item in worktree_records(root)}.get(path)
    if not path.is_dir() or record is None or record.bare or record.prunable is not None:
        return None
    return path


def require_worktree(root: Path, path: Path) -> Path:
    found = worktree_present(root, path)
    if found is None:
        raise WorktreeUnavailable(f"worktree is not a present worktree of this repository: {path}")
    return found


def head(root: Path) -> str:
    return revision(root, "HEAD")


def dirty(root: Path) -> list[str]:
    """Every name status lists, both names of a rename or copy, without a directory's trailing ``/``."""
    return sorted({path.rstrip("/") for path in dirty_paths(root)})


def committed(root: Path, base: str, final: str) -> list[str]:
    return sorted(changed_paths(root, base, final))


def count(root: Path, base: str, final: str) -> int:
    return int(run_git_text(root, "rev-list", "--count", f"{base}..{final}"))


def digest(root: Path, path: str) -> str | None:
    """The SHA-256 hex digest of ``path``'s content under ``root`` (a symbolic link's target text), or ``None`` when
    it is not a regular file or a link (missing, a directory or a submodule)."""
    target = root / path
    try:
        mode = target.lstat().st_mode
        if stat.S_ISLNK(mode):
            data = os.fsencode(os.readlink(target))
        elif stat.S_ISREG(mode):
            data = target.read_bytes()
        else:
            return None
    except OSError:
        return None
    return hashlib.sha256(data).hexdigest()
