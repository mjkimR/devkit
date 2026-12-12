"""Shared Git lookups for adaptive plans and boundaries."""

import re
from pathlib import Path

from devkit_core.core import run_git_text
from devkit_core.core.git import run_git_result

from devkit_adaptive.base.errors import RevisionUnresolved

_COMMIT = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})")


def common_dir(root: Path) -> Path:
    """The absolute common Git directory every worktree of ``root``'s repository shares."""
    return Path(run_git_text(root, "rev-parse", "--path-format=absolute", "--git-common-dir").strip())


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
