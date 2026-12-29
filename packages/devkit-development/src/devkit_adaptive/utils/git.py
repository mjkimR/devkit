"""Shared Git lookups for adaptive features."""

import re
from pathlib import Path

from devkit_core.core import run_git_text
from devkit_core.core.git import run_git_result

from devkit_adaptive.base.errors import RevisionUnresolved

_COMMIT = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})")


# [SHARED: common_dir topic=git summary="Return the Git directory that all worktrees of a repository share"]
# [USE_WHEN: "storing or locking adaptive state that every worktree of a repository must see"]
# [NOT_WHEN: "finding the top level of the current worktree"]
def common_dir(root: Path) -> Path:
    """The absolute common Git directory every worktree of ``root``'s repository shares."""
    return Path(run_git_text(root, "rev-parse", "--path-format=absolute", "--git-common-dir").strip())


# [SHARED: optional_revision topic=git summary="Resolve a revision to its full commit ID or return None"]
# [USE_WHEN: "checking adaptive state when HEAD may be unborn or a recorded commit may be missing"]
# [NOT_WHEN: "requiring a commit for an adaptive operation or resolving a tree or blob"]
def optional_revision(root: Path, value: str) -> str | None:
    """The full commit ID ``value`` names, or ``None`` when it names no commit."""
    result = run_git_result(
        root, "rev-parse", "--verify", "--quiet", "--end-of-options", value + "^{commit}", ok_returncodes=(0, 1, 128)
    )
    commit = result.stdout.decode("utf-8", "replace").strip()
    # A leading ``^`` makes rev-parse print ``^<id>``: only a bare full ID is a commit.
    return commit if not result.returncode and _COMMIT.fullmatch(commit) else None


# [SHARED: revision topic=git summary="Resolve a revision to its full commit ID or refuse it"]
# [USE_WHEN: "requiring a commit from a user or a record in adaptive code"]
# [NOT_WHEN: "resolving a tree or blob, or treating a missing revision as optional"]
def revision(root: Path, value: str) -> str:
    """The full commit ID ``value`` names; ``ADAPTIVE_REVISION_UNRESOLVED`` when it names no commit (an unborn
    HEAD included)."""
    commit = optional_revision(root, value)
    if commit is None:
        raise RevisionUnresolved(f"cannot resolve commit {value}")
    return commit
