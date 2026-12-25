"""Activity branch names every feature shares: Planning runs on ``plan-<slug>``, Development on ``dev-<slug>``, and the
retained base checkout is the main worktree on any other branch."""

from typing import TypeGuard

PLANNING_PREFIX = "plan-"
DEVELOPMENT_PREFIX = "dev-"


# [SHARED: is_activity_branch topic=delivery summary="Tell whether a branch is a Planning or Development branch"]
# [USE_WHEN: "treating plan-* and dev-* branches differently from other branches"]
# [NOT_WHEN: "telling a Planning branch from a Development branch"]
def is_activity_branch(branch: str) -> bool:
    """Whether ``branch`` is a Planning (``plan-*``) or Development (``dev-*``) branch."""
    return branch.startswith((PLANNING_PREFIX, DEVELOPMENT_PREFIX))


# [SHARED: is_retained_base topic=delivery summary="Tell whether a checkout is the main worktree on its base branch"]
# [USE_WHEN: "refusing or allowing an action that may run only in the base checkout"]
# [NOT_WHEN: "checking the branch of a linked task worktree"]
def is_retained_base(branch: str | None, linked: bool) -> TypeGuard[str]:
    """Whether a checkout on ``branch`` (``None`` or empty on a detached HEAD) is the retained base: the main worktree
    (not ``linked``) on a branch that is not an activity branch."""
    return not linked and bool(branch) and not is_activity_branch(branch)
