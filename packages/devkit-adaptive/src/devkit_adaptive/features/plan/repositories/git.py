"""Read the Git facts of ``plan --base`` without an index refresh, and write the plan changed-path file.

The changed-path file is the only write: ``<git-common-dir>/devkit-adaptive/plan/<key>.changed``, untracked state
shared by every worktree (DESIGN-adaptive-extension-schema, "Plan changed-path file"), replaced atomically.
"""

from __future__ import annotations

import os
import re
import tempfile
from collections.abc import Iterable
from pathlib import Path

from devkit_core.core import changed_paths, dirty_paths, run_git_text
from devkit_core.core.git import run_git_result
from devkit_dist.features.project.repositories.project import git_toplevel

from devkit_adaptive.base.errors import RepositoryUnsupported, RevisionUnresolved

PLAN_DIRECTORY = ("devkit-adaptive", "plan")
_COMMIT = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})")


def repository(root: Path) -> Path:
    """The top level of the Git work tree containing ``root``; ``ADAPTIVE_REPOSITORY_UNSUPPORTED`` outside Git."""
    found = git_toplevel(root)
    if found is None:
        raise RepositoryUnsupported(f"workspace root is not a Git worktree: {root}")
    return found.resolve()


def revision(root: Path, value: str) -> str:
    """The full commit ID ``value`` names; ``ADAPTIVE_REVISION_UNRESOLVED`` when it names no commit (an unborn
    HEAD included)."""
    result = run_git_result(
        root, "rev-parse", "--verify", "--quiet", "--end-of-options", value + "^{commit}", ok_returncodes=(0, 1, 128)
    )
    commit = result.stdout.decode("utf-8", "replace").strip()
    # A leading ``^`` makes rev-parse print ``^<id>``: only a bare full ID is a commit.
    if result.returncode or not _COMMIT.fullmatch(commit):
        raise RevisionUnresolved(f"cannot resolve commit {value}")
    return commit


def changes(root: Path, base: str, head: str) -> list[str]:
    """The committed paths of ``base..head`` without rename detection plus every uncommitted or untracked path of the
    worktree (both names of a rename), sorted and unique."""
    committed = changed_paths(root, base, head)
    uncommitted = (path.rstrip("/") for path in dirty_paths(root))
    return sorted({*committed, *uncommitted})


def common_dir(root: Path) -> Path:
    """The absolute common Git directory every worktree of ``root``'s repository shares."""
    return Path(run_git_text(root, "rev-parse", "--path-format=absolute", "--git-common-dir").strip())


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
