"""``devkit.hygiene`` extension: rejected proposals still in the base (``CAP-DLV-proposal-planning``).

A rejection never writes ``status: rejected``: one base commit deletes the draft and keeps what is still useful, and
the Planning branch is discarded unmerged (``CAP-DLV-proposal-planning`` rule 9). A ``rejected`` proposal on the base
is legacy (merged before that procedure) or a mistaken merge. A whole-workspace ``devkit rules check --phase
hygiene`` calls ``rejected_proposals(root)``, which reports each one as a ``SPEC_PROPOSAL_REJECTED_PENDING`` warning
whose fix applies the same procedure and reverts what the merged Planning branch changed outside the proposal
directory. A project without the ``development`` bundle is left alone.

``planned_rules(root)``, the ``spec-planned-rules`` extension, reports planned direction (``ADR-bare-planned-markers``,
``CAP-GOV-spec-rules`` section 3.18) as notices without reading any work document's status:
``SPEC_PLANNED_MALFORMED`` and ``SPEC_PARTIAL_MALFORMED`` for a malformed marker of a rule of a capability or
invariant document (a legacy ``[planned: <ID>]`` included), ``SPEC_PLANNED_DOCUMENT_LIVE`` for a current
``status: planned`` Living Spec document whose entrypoints all exist, and one ``SPEC_PLANNED_INVENTORY`` counting
planned rules, partial rules and planned documents. Nothing here fails the run.
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from devkit.advisory import AdvisoryError
from devkit_agt.features.rules import workflow_ids
from devkit_core.core import FrontmatterError
from devkit_core.core.frontmatter import parse
from devkit_dist.features.project import read_development_approach
from devkit_docs.base.layout import PROPOSALS

from devkit_spec.base.axes import is_sdd_owned
from devkit_spec.base.errors import (
    MilestoneDoneUnsettledWarning,
    MilestoneDroppedUnsettledWarning,
    PartialMalformedNotice,
    PlannedDocumentLiveNotice,
    PlannedInventoryNotice,
    PlannedMalformedNotice,
    ProposalRejectedPendingWarning,
)

if TYPE_CHECKING:
    from devkit_docs.features.documents import Document


def _anchors(root: Path) -> list[Path]:
    directory = root / PROPOSALS
    bundles = [path / "proposal.md" for path in directory.glob("PROP-*") if path.is_dir()]
    singles = [path for path in directory.glob("PROP-*.md") if path.is_file()]
    return sorted(path for path in [*bundles, *singles] if path.is_file())


def rejected_proposals(root: Path) -> list[AdvisoryError] | None:
    """One ``SPEC_PROPOSAL_REJECTED_PENDING`` warning per rejected proposal of the base; ``None`` without the bundle."""
    adaptive = read_development_approach(root).approach == "adaptive-dev"
    if not adaptive and not (root / ".devkit" / "managed" / "development").is_dir():
        return None
    found: list[AdvisoryError] = []
    for anchor in _anchors(root):
        try:
            data = parse(anchor.read_text("utf-8")).data or {}
            if adaptive and not is_sdd_owned(workflow_ids(data)):
                continue
            status = data.get("status")
        except (FrontmatterError, OSError, UnicodeError):
            continue  # the spec-format rule reports an unreadable proposal
        if status != "rejected":
            continue
        rel = anchor.relative_to(root).as_posix()
        target = rel.removesuffix("/proposal.md")
        found.append(
            ProposalRejectedPendingWarning(
                f"{target} is rejected and still in the base",
                target_files=[rel],
                fix=f"Find the commit that set the status and its reason (git log -1 --format='%H %B' -S'status:"
                f" rejected' -- {rel}), then apply the rejection procedure (the spec skill's"
                f" references/proposal-rejection.md) in one base commit: a rejection ADR when the rejection is"
                f" lasting, feedback retirement, the prerequisite disposition, the revert of what the merged"
                f" Planning branch changed outside {target} and the deletion of {target}",
            )
        )
    return [*found, *milestone_members(root)] or None


def milestone_members(root: Path) -> list[AdvisoryError]:
    """Warn from base documents only; branch checks belong to Backlog decisions."""
    from devkit_docs.features.documents import MILESTONE_ARCHIVED_STATUSES, DocumentIndex
    from devkit_docs.features.documents.models.ids import Kind
    from devkit_docs.features.documents.models.model import is_unit_anchor

    index = DocumentIndex.load(root)
    found: list[AdvisoryError] = []
    closed = [d for d in index.documents if d.kind is Kind.MILESTONE and d.status in MILESTONE_ARCHIVED_STATUSES]
    if not closed:
        return found
    adaptive = read_development_approach(root).approach == "adaptive-dev"
    for milestone in closed:
        members: list[Document] = []
        for proposal_id in milestone.proposals:
            resolved = index.canonical(proposal_id)
            if resolved is None or resolved[1] is not None:
                continue
            proposal = resolved[0]
            if (
                proposal.kind is not Kind.PROPOSAL
                or not is_unit_anchor(proposal)
                or proposal.status.lower() == "rejected"
            ):
                continue
            if not adaptive or is_sdd_owned(workflow_ids(proposal.frontmatter)):
                members.append(proposal)
        if not members:
            continue
        warning = MilestoneDoneUnsettledWarning if milestone.status == "done" else MilestoneDroppedUnsettledWarning
        found.append(
            warning(
                f"{milestone.id} is {milestone.status} with unsettled members: {', '.join(d.id for d in members)}",
                target_files=[milestone.path, *(d.path for d in members)],
                fix="Review each listed member in Backlog. Move or remove its entry in the roadmap, reject the proposal or complete the outstanding work before closing the milestone",
            )
        )
    return found


def planned_rules(root: Path) -> list[AdvisoryError] | None:
    """The planned-direction notices of the workspace; ``None`` without the bundle or without any."""
    if not (root / ".devkit" / "managed" / "development").is_dir():
        return None
    from devkit_docs.features.documents import (
        PARTIAL,
        PLANNED,
        DocumentIndex,
        Rule,
        definition,
        living_status,
    )
    from devkit_docs.features.documents.models.ids import rule_id

    index = DocumentIndex.load(root)
    found: list[AdvisoryError] = []
    planned_in: set[str] = set()
    counts = {PLANNED: 0, PARTIAL: 0, "documents": 0}

    def notice(kind: type[AdvisoryError], document: Document, rule: Rule, message: str) -> None:
        name = rule_id(document.id, rule.slug) if rule.slug else document.id
        found.append(kind(f"{name} {message}", target_files=[f"{document.path}:{rule.line}"]))

    for document in sorted(index.documents, key=lambda d: d.path):
        if definition(document.kind).rules:
            for rule in document.rules:
                if rule.marker not in (PLANNED, PARTIAL):
                    continue
                counts[rule.marker] += 1
                if rule.marker == PLANNED:
                    planned_in.add(document.id)
                if rule.malformed:
                    kind = PlannedMalformedNotice if rule.marker == PLANNED else PartialMalformedNotice
                    notice(kind, document, rule, f"has a malformed {rule.marker} marker")
        if not definition(document.kind).living_spec or index.is_browsing_historical(document):
            continue
        if living_status(document.frontmatter.get("status")) != PLANNED:
            continue
        counts["documents"] += 1
        entrypoints = _entrypoints(document)
        if entrypoints and all((root / path).exists() for path in entrypoints):
            found.append(
                PlannedDocumentLiveNotice(
                    f"{document.id} is status: planned but all of its entrypoints exist", target_files=[document.path]
                )
            )
    if any(counts.values()):
        found.append(
            PlannedInventoryNotice(
                f"planned inventory: {counts[PLANNED]} planned rules, {counts[PARTIAL]} partial rules,"
                f" {counts['documents']} planned documents",
                target_files=sorted(planned_in),
            )
        )
    return found or None


def _entrypoints(document: Document) -> list[str]:
    """The workspace-relative paths the frontmatter ``entrypoints`` lists (a single string counts as one)."""
    value = document.frontmatter.get("entrypoints")
    if isinstance(value, str):
        value = [value]
    if not isinstance(value, list):
        return []
    return [item.strip() for item in value if isinstance(item, str) and item.strip()]
