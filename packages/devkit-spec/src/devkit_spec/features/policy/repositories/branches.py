"""Activity branches: Development runs on ``dev-<slug>``, Planning on ``plan-<slug>`` (01 §4.7).

``current_branch`` reads the branch of a checkout; ``require_development_branch`` refuses to write a slug's
Development unit (a spec bundle from ``devkit spec new`` or a proposal handoff) on any other branch, in a linked
worktree and in the base checkout alike: the unit would land on another task's branch, or on the base itself.
``base_checkout_problem`` is the positive check of a direct acceptance, which is Backlog work on the base checkout.
Outside Git nothing is checked. ``recorded_base``, ``base_marker_key`` and ``unit_marker_key`` name the
``devkit worktree`` branch markers for features that do not depend on ``devkit_agt.features.worktree`` themselves.
"""

from __future__ import annotations

from pathlib import Path

from devkit.advisory import AdvisoryError
from devkit_agt.features.worktree import BASE_KEY, UNIT_KEY, branch_marker, marker_key
from devkit_core.core import GitError, run_git, run_git_text
from devkit_dist.features.project.models.invocation import AGENT_INVOCATION as DEVKIT

from devkit_spec.base.branches import DEVELOPMENT_PREFIX, PLANNING_PREFIX, is_activity_branch
from devkit_spec.base.units import is_spec_dir

BRANCH_LIMIT = 64  # devkit worktree's limit on an activity branch name
SLUG_LIMIT = BRANCH_LIMIT - len(PLANNING_PREFIX)  # so plan-<slug> and dev-<slug> both fit


def base_marker_key(branch: str) -> str:
    """The configuration key of the base ``devkit worktree start`` recorded for ``branch`` (``devkitBase``)."""
    return marker_key(branch, BASE_KEY)


def unit_marker_key(branch: str) -> str:
    """The configuration key of the unit ``devkit worktree`` attached ``branch`` to (``devkitUnit``)."""
    return marker_key(branch, UNIT_KEY)


def recorded_base(root: Path, branch: str) -> str:
    """The base ``devkit worktree start`` recorded for ``branch``; ``""`` when none is. Other Git failures raise."""
    return branch_marker(root, branch, BASE_KEY)


def checkout(root: Path) -> tuple[bool, str] | None:
    """``(linked, branch)`` of the checkout at ``root`` (``branch`` empty on a detached HEAD); ``None`` outside Git.

    A ``GitError`` without an exit status (Git missing, a timeout) propagates.
    """
    try:
        dirs = run_git_text(root, "rev-parse", "--path-format=absolute", "--git-common-dir", "--git-dir").splitlines()
    except GitError as exc:
        if exc.returncode is None:
            raise
        return None
    common, git_dir = (Path(line).resolve() for line in dirs[:2])
    try:
        branch = run_git(root, "symbolic-ref", "--quiet", "--short", "HEAD").decode().strip()
    except GitError as exc:
        if exc.returncode is None:
            raise
        branch = ""
    return common != git_dir, branch


def require_development_branch(root: Path, slug: str, action: str, error: type[AdvisoryError]) -> None:
    """Refuse ``action`` for ``slug`` unless the checkout at ``root`` is on ``dev-<slug>``; raises ``error``."""
    found = checkout(root)
    if found is None:
        return
    linked, branch = found
    expected = f"{DEVELOPMENT_PREFIX}{slug}"
    if branch == expected:
        return
    where = "worktree" if linked else "checkout"
    start = f"{DEVKIT} worktree start {expected}"
    unit = _branch_unit(root, expected, slug)
    if unit is not None:
        how = f"`{start} --existing-branch {expected} --unit {unit}` in the base checkout continues the existing branch"
    else:
        how = f"in the base checkout `{start}` (cd to the path it prints) or `{start} --no-worktree`"
    raise error(
        f"{action} of {slug} in the {where} of branch {branch or '- (detached HEAD)'}; it runs on branch {expected}",
        target_files=[expected],
        fix=f"Run it on {expected}: {how}. Then rerun there",
    )


def _branch_unit(root: Path, branch: str, slug: str) -> str | None:
    """The committed unit directory of ``slug`` on the local ``branch`` (a spec bundle, else the proposal), relative to
    ``root``; ``None`` when the branch or a unique unit does not exist."""
    try:
        listed = run_git_text(root, "ls-tree", "-d", "--name-only", f"refs/heads/{branch}", "specs/")
        months = [line for line in listed.splitlines() if line]
        bundles = [
            line
            for month in months
            for line in run_git_text(
                root, "ls-tree", "-d", "--name-only", f"refs/heads/{branch}", f"{month}/"
            ).splitlines()
            if is_spec_dir(line.rpartition("/")[2], slug)
        ]
    except GitError as exc:
        if exc.returncode is None:
            raise
        return None
    if len(bundles) == 1:
        return bundles[0]
    return None


def base_checkout_problem(root: Path) -> str | None:
    """Why the checkout at ``root`` is not the base checkout on the integration base, or ``None`` when it is.

    The base checkout is the main worktree (not a linked one) on a branch, not ``plan-*`` or ``dev-*``; when
    ``refs/remotes/origin/HEAD`` resolves, the branch must be its target. Without it the main worktree's branch is the
    base, as ``devkit worktree`` treats it. ``None`` outside Git, where nothing is checked.
    """
    found = checkout(root)
    if found is None:
        return None
    linked, branch = found
    if linked:
        return "the checkout is a linked worktree, not the base checkout"
    if not branch:
        return "the base checkout is on a detached HEAD, not on its base branch"
    if is_activity_branch(branch):
        return f"the base checkout is on activity branch {branch}, not on its base branch"
    try:
        remote = run_git(root, "symbolic-ref", "--quiet", "refs/remotes/origin/HEAD").decode().strip()
    except GitError as exc:
        if exc.returncode is None:
            raise
        remote = ""
    base = remote.removeprefix("refs/remotes/origin/")
    if base and branch != base:
        return f"the base checkout is on branch {branch}, not on the integration base {base} (origin/HEAD)"
    return None


def planning_branch_elsewhere(root: Path, slug: str) -> str | None:
    """The ``plan-<slug>`` ref of ``slug`` when it exists and the checkout at ``root`` is not on it; ``None`` when
    there is none or the checkout is on it. A proposal in Planning is changed on that branch only (01 §4.7)."""
    branch = planning_branches(root).get(slug)
    if branch is None:
        return None
    found = checkout(root)
    if found is not None and found[1] == f"{PLANNING_PREFIX}{slug}":
        return None
    return branch


def planning_branches(root: Path) -> dict[str, str]:
    """``slug -> ref`` for every ``plan-<slug>`` branch, local or fetched from a remote (``refs/remotes/*/``); the
    local ref wins. Empty outside Git. Planning is running for such a slug (01 §4.7): devkit fetches nothing, so a
    branch made elsewhere shows only once it was fetched."""
    try:
        listed = run_git(
            root,
            "for-each-ref",
            "--format=%(refname)",
            f"refs/heads/{PLANNING_PREFIX}*",
            f"refs/remotes/*/{PLANNING_PREFIX}*",
        ).decode()
    except GitError as exc:
        if exc.returncode is None:
            raise
        return {}
    found: dict[str, str] = {}
    for ref in listed.splitlines():
        short = ref.removeprefix("refs/heads/").removeprefix("refs/remotes/")
        name = short.rsplit("/", 1)[-1] if ref.startswith("refs/remotes/") else short
        if not name.startswith(PLANNING_PREFIX) or ref.endswith("/HEAD"):
            continue
        slug = name.removeprefix(PLANNING_PREFIX)
        if ref.startswith("refs/heads/") or slug not in found:
            found[slug] = short
    return found
