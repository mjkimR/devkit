"""``devkit.attach_check`` extension: is the unit the one of the activity branch it is attached to?

devkit calls ``attach_check(root, branch, unit, tip)`` before ``devkit worktree start <branch> --existing-branch
... --unit <unit>`` changes anything, with the base checkout's root, the activity branch (``plan-<slug>`` or
``dev-<slug>``), the unit directory relative to that root and the commit the branch is attached at. devkit itself
checks only the branch name and that the directory exists at ``tip``; which unit belongs to which activity is
spec-driven knowledge, so it is checked here (``CAP-DLV-delivery-workflows``):

- ``plan-<slug>``: the proposal bundle ``docs/work/proposals/PROP-<slug>`` bound to ``sdd-proposal``, neither
  ``rejected`` (a legacy rejected proposal is never resumed; the rejection procedure removes it) nor marked
  ``needs_decompose`` (Backlog splits it first); its advisory ``size`` is never read;
- ``dev-<slug>``: the spec bundle ``specs/<YYYY-MM>/<YYYYMMDD>-<slug>`` bound to an ``sdd-spec-*`` workflow, or,
  before Development's first step handed it off, the accepted proposal bundle ``docs/work/proposals/PROP-<slug>``.

The files are read at ``tip`` through Git, since no worktree may exist yet. Each mismatch is a reason to refuse
(``WORKTREE_ATTACH_REFUSED``); a Git failure other than a missing file propagates, and devkit refuses then too
(``WORKTREE_ATTACH_CHECK_FAILED``).
"""

from __future__ import annotations

from pathlib import Path, PurePosixPath

from devkit_agt.features.rules import committed_anchors
from devkit_core.core import FrontmatterError, GitError, run_git
from devkit_core.core.frontmatter import parse
from devkit_dist.features.project import read_development_approach
from devkit_docs.base.layout import unnamespaced
from devkit_docs.features.documents.services.workspace import classify_workspace

from devkit_spec.base.axes import PROPOSAL_WORKFLOW, SPEC_WORKFLOW_PREFIX, is_sdd_owned
from devkit_spec.base.units import PROPOSAL_UNIT, SPEC_UNIT


def _anchor(root: Path, tip: str, unit: str, name: str) -> dict[str, object] | None:
    """The frontmatter of ``<unit>/<name>`` at ``tip``; ``None`` when the file is not there."""
    try:
        text = run_git(root, "show", f"{tip}:{unit}/{name}").decode("utf-8", errors="replace")
    except GitError as exc:
        if exc.returncode is None:
            raise
        return None
    try:
        meta = parse(text).data or {}
    except FrontmatterError as exc:
        return {"__error__": str(exc)}
    if "approach" in meta or meta.get("status") in ("queued", "returned"):
        names = run_git(root, "ls-tree", "-rz", "--name-only", tip, "--", unit).decode().split("\0")
        owner = classify_workspace(root, f"{unit}/{name}", text=text, files=names)
        if owner.problem:
            return {"__error__": owner.problem}
    return meta


def _bound(meta: dict[str, object] | None, unit: str, name: str, tip: str) -> tuple[str, list[str]]:
    """The workflow the anchor binds, with the reasons it cannot be read."""
    if meta is None:
        return "", [f"{unit} has no {name} at {tip[:7]}"]
    if "__error__" in meta:
        return "", [f"{unit}/{name} at {tip[:7]} has unreadable frontmatter: {meta['__error__']}"]
    workflow = meta.get("workflow")
    return (workflow if isinstance(workflow, str) else ""), []


def attach_check(root: Path, branch: str, unit: str, tip: str) -> list[str]:
    """The reasons ``unit`` at ``tip`` is not the unit of the activity branch ``branch``; empty when it is."""
    unit = unit.strip("/")
    proposal, spec = PROPOSAL_UNIT.fullmatch(unit), SPEC_UNIT.fullmatch(unit)
    anchor = "spec.md" if spec else "proposal.md"
    known_path = spec or PROPOSAL_UNIT.fullmatch(unnamespaced(unit))
    meta = _anchor(root, tip, unit, anchor) if known_path else None
    if meta and "__error__" in meta:
        return _bound(meta, unit, anchor, tip)[1]
    if meta and "approach" in meta:
        return []  # A valid Adaptive or neutral workspace is outside SDD attachment.
    if read_development_approach(root).approach == "adaptive-dev":
        bindings = committed_anchors(root, tip)
        if not any(
            PurePosixPath(path).parent == PurePosixPath(unit.strip("/") or ".") and is_sdd_owned(ids)
            for path, ids in bindings.items()
        ):
            return []
    activity, _, slug = branch.partition("-")
    if activity == "plan":
        if proposal is None:
            return [
                f"{unit} is not a proposal bundle docs/work/proposals/PROP-<slug>; a plan- branch carries a proposal"
            ]
        match, expected = proposal, f"bound to {PROPOSAL_WORKFLOW}"
    elif activity == "dev":
        if spec is None and proposal is None:
            return [
                f"{unit} is neither a spec bundle specs/<YYYY-MM>/<YYYYMMDD>-<slug> nor a proposal bundle"
                " docs/work/proposals/PROP-<slug>; a dev- branch carries a spec, or the accepted proposal before its handoff"
            ]
        match = spec or proposal
        expected = (
            f"bound to an {SPEC_WORKFLOW_PREFIX}* workflow" if spec else f"accepted and bound to {PROPOSAL_WORKFLOW}"
        )
    else:
        return [f"{branch} is not a plan- or dev- activity branch"]
    assert match is not None
    reasons = []
    if match["slug"] != slug:
        reasons.append(f"{unit} is the unit of slug {match['slug']}, not of {branch}")
    workflow, problems = _bound(meta, unit, anchor, tip)
    if problems:
        return reasons + problems
    fits = workflow.startswith(SPEC_WORKFLOW_PREFIX) if anchor == "spec.md" else workflow == PROPOSAL_WORKFLOW
    if anchor == "proposal.md" and activity == "dev" and meta is not None and meta.get("status") != "accepted":
        fits = False
    if anchor == "proposal.md" and activity == "plan" and meta is not None:
        if meta.get("status") == "rejected":
            reasons.append(
                f"{unit} is rejected: a rejected proposal is never resumed; remove it with the rejection procedure"
            )
        if meta.get("needs_decompose") is True:
            reasons.append(f"{unit} is marked needs_decompose: Backlog splits it before Planning")
    if not fits:
        reasons.append(f"{unit}/{anchor} at {tip[:7]} is not {expected} (workflow: {workflow or '-'})")
    return reasons
