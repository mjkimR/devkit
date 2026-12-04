"""``devkit.hygiene`` extension: rejected proposals still in the base (01 §6.2, ``CAP-DLV-proposal-planning``).

A rejection never writes ``status: rejected``: one base commit deletes the draft and keeps what is still useful, and
the Planning branch is discarded unmerged (``CAP-DLV-proposal-planning`` rule 9). A ``rejected`` proposal on the base
is legacy (merged before that procedure) or a mistaken merge. A whole-workspace ``devkit rules check --phase
hygiene`` calls ``rejected_proposals(root)``, which reports each one as a ``SPEC_PROPOSAL_REJECTED_PENDING`` warning
whose fix applies the same procedure and reverts what the merged Planning branch changed outside the proposal
directory. A project without the ``spec`` bundle is left alone.

``planned_rules(root)``, the ``spec-planned-rules`` extension, reports the markers of capability rules
(``ADR-rule-markers``, ``CAP-GOV-spec-rules`` section 3.18) as notices: ``SPEC_PLANNED_WITHOUT_WORK`` for a
``planned`` marker without a proposal or spec ID, ``SPEC_PLANNED_WORK_ENDED`` for one whose work is a rejected
proposal, a completed spec or nothing, and ``SPEC_PARTIAL_MALFORMED`` for a malformed ``partial`` marker. Open work
raises nothing, and nothing here fails the run.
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

from devkit_spec.base.errors import (
    PartialMalformedNotice,
    PlannedWithoutWorkNotice,
    PlannedWorkEndedNotice,
    ProposalRejectedPendingWarning,
)

if TYPE_CHECKING:
    from devkit_docs.features.documents import DocumentIndex


def _anchors(root: Path) -> list[Path]:
    directory = root / PROPOSALS
    if not directory.is_dir():
        return []
    bundles = [path / "proposal.md" for path in directory.glob("PROP-*") if path.is_dir()]
    singles = [path for path in directory.glob("PROP-*.md") if path.is_file()]
    return sorted(path for path in [*bundles, *singles] if path.is_file())


def rejected_proposals(root: Path) -> list[AdvisoryError] | None:
    """One ``SPEC_PROPOSAL_REJECTED_PENDING`` warning per rejected proposal of the base; ``None`` without the bundle."""
    adaptive = read_development_approach(root).approach == "adaptive-dev"
    if not adaptive and not (root / ".devkit" / "managed" / "spec").is_dir():
        return None
    found: list[AdvisoryError] = []
    for anchor in _anchors(root):
        try:
            data = parse(anchor.read_text("utf-8")).data or {}
            if adaptive and not any(w.startswith("sdd-") for w in workflow_ids(data)):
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
                f" rejected' -- {rel}), then apply the rejection procedure (sdd-proposal Gate rules) in one"
                f" base commit: a rejection ADR when the rejection is lasting, feedback retirement, the prerequisite"
                f" disposition, the revert of what the merged Planning branch changed outside {target} and the"
                f" deletion of {target}",
            )
        )
    return [*found, *milestone_members(root)] or None


def milestone_members(root: Path) -> list[AdvisoryError]:
    """Warn from base documents only; branch checks belong to Backlog decisions."""
    from devkit_docs.features.documents import DocumentIndex
    from devkit_docs.features.documents.models.ids import Kind
    from devkit_docs.features.documents.models.model import is_unit_anchor

    from devkit_spec.base.errors import MilestoneDoneUnsettledWarning, MilestoneDroppedUnsettledWarning

    index = DocumentIndex.load(root)
    found: list[AdvisoryError] = []
    for milestone in index.documents:
        if milestone.kind is not Kind.MILESTONE or milestone.status not in {"done", "dropped"}:
            continue
        members = [
            d
            for d in index.documents
            if (
                read_development_approach(root).approach != "adaptive-dev"
                or any(w.startswith("sdd-") for w in workflow_ids(d.frontmatter))
            )
            and is_unit_anchor(d)
            and d.kind is Kind.PROPOSAL
            and isinstance(d.frontmatter.get("milestone"), str)
            and index.canonical_id(d.frontmatter["milestone"].strip()) == milestone.id
            and not (d.kind is Kind.PROPOSAL and d.status.lower() == "rejected")
        ]
        if not members:
            continue
        warning = MilestoneDoneUnsettledWarning if milestone.status == "done" else MilestoneDroppedUnsettledWarning
        found.append(
            warning(
                f"{milestone.id} is {milestone.status} with unsettled members: {', '.join(d.id for d in members)}",
                target_files=[milestone.path, *(d.path for d in members)],
                fix="Review each listed member in Backlog; reassign or clear its milestone, reject a proposal, or complete the outstanding work before closing the milestone",
            )
        )
    return found


def planned_rules(root: Path) -> list[AdvisoryError] | None:
    """One notice per capability rule whose marker needs attention; ``None`` without the bundle or without any."""
    if not (root / ".devkit" / "managed" / "spec").is_dir():
        return None
    from devkit_docs.features.documents import PARTIAL, PLANNED, Document, DocumentIndex, Rule
    from devkit_docs.features.documents.models.ids import Kind, rule_id

    index = DocumentIndex.load(root)
    found: list[AdvisoryError] = []

    def notice(kind: type[AdvisoryError], document: Document, rule: Rule, message: str, fix: str) -> None:
        name = rule_id(document.id, rule.slug) if rule.slug else document.id
        found.append(kind(f"{name} {message}", target_files=[f"{document.path}:{rule.line}"], fix=fix))

    for document in sorted(index.documents, key=lambda d: d.path):
        if document.kind is not Kind.CAPABILITY:
            continue
        for rule in document.rules:
            if rule.marker == PARTIAL and rule.malformed:
                notice(
                    PartialMalformedNotice,
                    document,
                    rule,
                    "has a malformed partial marker",
                    "Write a bare [partial] and state the limit in the rule text; write remaining work as a separate"
                    " planned rule",
                )
            if rule.marker != PLANNED:
                continue
            work = rule.work
            if work is None or not work.startswith(("PROP-", "SPEC-")):
                notice(
                    PlannedWithoutWorkNotice,
                    document,
                    rule,
                    "is planned without a proposal or spec",
                    "Write [planned: <PROP or SPEC ID>] naming the work that delivers the rule, or remove the rule",
                )
                continue
            ended = _ended(index, work)
            if ended is not None:
                notice(
                    PlannedWorkEndedNotice,
                    document,
                    rule,
                    f"is planned for {work}, which {ended}",
                    "Remove the marker if the rule was delivered, re-point it to an open proposal or spec, or delete"
                    " the rule",
                )
    return found or None


def _ended(index: DocumentIndex, work: str) -> str | None:
    """Why the work item ``work`` has ended (rejected, completed or missing), or ``None`` while it is open."""
    from devkit_docs.features.documents.models.ids import Kind

    found = index.canonical(work)
    if found is None and work.startswith("PROP-"):
        found = index.canonical("SPEC-" + work.removeprefix("PROP-"))
    if found is None:
        return "does not exist"
    status = found[0].status.lower()
    if found[0].kind is Kind.PROPOSAL and status == "rejected":
        return "is rejected"
    if found[0].kind is Kind.SPEC and status == "completed":
        return "is completed"
    return None
