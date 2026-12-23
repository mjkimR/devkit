"""Read the Git facts of ``plan --base`` without an index refresh, and write the plan changed-path file.

The changed-path file is the only write: ``<git-common-dir>/devkit-adaptive/plan/<key>.changed``, untracked state
shared by every worktree (DESIGN-adaptive-extension-schema, "Plan changed-path file"), replaced atomically.
"""

from __future__ import annotations

import os
import tempfile
from collections.abc import Iterable
from pathlib import Path

from devkit_core.core import changed_paths, dirty_paths
from devkit_dist.features.project.repositories.project import git_toplevel

from devkit_adaptive.base.errors import RepositoryUnsupported
from devkit_adaptive.utils.git import common_dir

PLAN_DIRECTORY = ("devkit-adaptive", "plan")


def repository(root: Path) -> Path:
    """The top level of the Git work tree containing ``root``; ``ADAPTIVE_REPOSITORY_UNSUPPORTED`` outside Git."""
    found = git_toplevel(root)
    if found is None:
        raise RepositoryUnsupported(f"workspace root is not a Git worktree: {root}")
    return found.resolve()


def changes(root: Path, base: str, head: str) -> list[str]:
    """The committed paths of ``base..head`` without rename detection plus every uncommitted or untracked path of the
    worktree (both names of a rename), sorted and unique."""
    committed = changed_paths(root, base, head)
    uncommitted = (path.rstrip("/") for path in dirty_paths(root))
    return sorted({*committed, *uncommitted})


def write_changed(root: Path, key: str, paths: Iterable[str]) -> Path:
    """Replace ``<git-common-dir>/devkit-adaptive/plan/<key>.changed`` with ``paths``, one per line, sorted, unique
    and newline-terminated, in UTF-8; return its absolute path."""
    directory = common_dir(root).joinpath(*PLAN_DIRECTORY)
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / f"{key}.changed"
    data = "".join(f"{path}\n" for path in sorted(set(paths))).encode("utf-8", "surrogateescape")
    handle, temporary = tempfile.mkstemp(prefix=f".{key}.", suffix=".tmp", dir=directory)
    try:
        with os.fdopen(handle, "wb") as stream:
            stream.write(data)
        os.replace(temporary, target)
    except BaseException:
        Path(temporary).unlink(missing_ok=True)
        raise
    return target
