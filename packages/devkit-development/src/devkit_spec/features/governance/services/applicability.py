"""SDD rule applicability to explicitly retained workflow ownership."""

from pathlib import PurePosixPath

from devkit_agt.features.rules import RuleContext, RuleOmission, Violation, committed_anchors, workflow_ids
from devkit_agt.features.rules.services.builtins import BaseRule
from devkit_core.core import FrontmatterError
from devkit_dist.features.project import read_development_approach
from devkit_docs.base.layout import anchor_of
from devkit_docs.features.governance import document_index, workspace_problems

from devkit_spec.base.axes import is_sdd_owned
from devkit_spec.features.governance.services.ownership import changed_ownership, removed_proposals, verified_removal


def _lost(ctx: RuleContext) -> set[str]:
    return ctx.cache.get_or_compute("spec.changed-ownership", lambda: changed_ownership(ctx))


def uncertain(ctx: RuleContext, anchor: str) -> bool:
    """A conflicted workspace still needs checking, but never automated lifecycle edits."""
    return anchor in workspace_problems(ctx) or anchor in _lost(ctx)


def sdd_anchors(ctx: RuleContext) -> set[str]:
    return ctx.cache.get_or_compute("spec.sdd-ownership", lambda: _sdd_anchors(ctx))


def _sdd_anchors(ctx: RuleContext) -> set[str]:
    found = set(workspace_problems(ctx)) | _lost(ctx)
    for path in ctx.cache.find_files(ctx.workspace_root, extensions=(".md",)):
        text = ctx.cache.read_text(path)
        if not text or not text.startswith("---") or "workflow" not in text.split("---", 2)[1]:
            continue
        try:
            data = ctx.cache.get_frontmatter(path)
        except FrontmatterError:
            continue
        if is_sdd_owned(workflow_ids(data or {})):
            found.add(ctx.cache.relative_name(path))
    if ctx.snapshot is not None:
        found.update(
            p for p, ids in committed_anchors(ctx.snapshot.root, ctx.snapshot.base).items() if is_sdd_owned(ids)
        )
    return found


def applies(ctx: RuleContext, path: str) -> bool:
    anchor = anchor_of(path) or path
    workspace = document_index(ctx).workspaces.get(anchor)
    if workspace and workspace.kind in ("neutral", "adaptive") and anchor not in _lost(ctx):
        return False
    if read_development_approach(ctx.workspace_root).approach == "sdd":
        return True
    return any(_in_unit(anchor, path) for anchor in sdd_anchors(ctx))


def _in_unit(anchor: str, path: str) -> bool:
    """Whether ``path`` belongs to the unit of ``anchor``: a root-level anchor owns every path."""
    directory = str(PurePosixPath(anchor).parent)
    return directory == "." or path == anchor or path.startswith(directory + "/")


def _removed(ctx: RuleContext) -> set[str]:
    snapshot = ctx.snapshot
    if snapshot is None:
        return set()
    return ctx.cache.get_or_compute("spec.removed-proposals", lambda: removed_proposals(snapshot))


class LifecycleRule(BaseRule):
    def omission(self, ctx: RuleContext) -> RuleOmission | None:
        if read_development_approach(ctx.workspace_root).approach == "sdd":
            return None
        if self.id == "RULE-spec-lifecycle" and _removed(ctx):
            return None
        candidates = tuple(ctx.targets) + (ctx.snapshot.deleted if ctx.snapshot else ())
        if any(not candidates or any(_in_unit(anchor, path) for path in candidates) for anchor in sdd_anchors(ctx)):
            return None
        return RuleOmission(self.id, "SDD_LIFECYCLE_INACTIVE", "adaptive-dev: no targeted retained SDD unit")


def binding_violations(ctx: RuleContext, rule_id: str) -> list[Violation]:
    lost = {
        anchor
        for anchor in _lost(ctx)
        if ctx.is_file_targeted(anchor) or any(_in_unit(anchor, path) for path in ctx.targets)
    }
    if ctx.snapshot is not None and read_development_approach(ctx.workspace_root).approach == "adaptive-dev":
        lost.update(_unverified(ctx))
    return [
        Violation(
            rule_id,
            anchor,
            1,
            "Retained workspace ownership or SDD binding was removed",
            remediation="Restore the retained anchor and binding and settle the existing work through its original approach",
        )
        for anchor in sorted(lost)
    ]


def _unverified(ctx: RuleContext) -> set[str]:
    assert ctx.snapshot is not None
    prior = committed_anchors(ctx.snapshot.root, ctx.snapshot.base)
    changed = ctx.snapshot.changed + ctx.snapshot.deleted
    found = set()
    removed = _removed(ctx)
    anchors = {
        anchor for anchor, ids in prior.items() if is_sdd_owned(ids) and any(_in_unit(anchor, p) for p in changed)
    }
    for anchor in sorted(anchors | removed):
        try:
            data = ctx.cache.get_frontmatter(anchor) or {}
        except (OSError, FrontmatterError):
            data = {}
        if (
            anchor in removed or anchor in ctx.snapshot.deleted or not is_sdd_owned(workflow_ids(data))
        ) and not verified_removal(ctx.snapshot, anchor):
            found.add(anchor)
    return found
