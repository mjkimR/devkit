"""Activity branch names every feature shares: Planning runs on ``plan-<slug>``, Development on ``dev-<slug>``, and the
retained base checkout is the main worktree on any other branch (01 §4.7)."""

from typing import TypeGuard

PLANNING_PREFIX = "plan-"
DEVELOPMENT_PREFIX = "dev-"


def is_activity_branch(branch: str) -> bool:
    """Whether ``branch`` is a Planning (``plan-*``) or Development (``dev-*``) branch."""
    return branch.startswith((PLANNING_PREFIX, DEVELOPMENT_PREFIX))


def is_retained_base(branch: str | None, linked: bool) -> TypeGuard[str]:
    """Whether a checkout on ``branch`` (``None`` or empty on a detached HEAD) is the retained base: the main worktree
    (not ``linked``) on a branch that is not an activity branch."""
    return not linked and bool(branch) and not is_activity_branch(branch)
