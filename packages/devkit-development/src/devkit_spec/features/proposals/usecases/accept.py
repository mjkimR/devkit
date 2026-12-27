"""Record the user's acceptance of a proposal in one validated step.

``AcceptProposalUseCase`` is the one writer of an acceptance (``ADR-direct-acceptance-command-and-handoff-guard``), run
after explicit acceptance or owning policy delegation. Its form follows from the status and ``direct``:

- ``planning``: a proposal in review (``status: reviewing``) on its ``plan-<slug>``, the acceptance after Planning;
  on the CLI only ``devkit spec proposal accept-plan`` reaches it (``PlanAcceptUseCase``);
- ``direct``: an eligible draft (``ADR-eligibility-for-direct-acceptance``) on the base checkout, Backlog work
  without a Planning run;
- ``repair``: with ``direct``, a proposal already ``accepted`` that has no effective ``gate:plan-accept`` and no
  ``worker`` envelope (no Planning ran), held to every direct condition except the status.

It writes ``status: accepted`` (not for a repair) and records ``gate:plan-accept`` through devkit's
``record_answer``, so the workflow decides whether ``collect-feedback`` holds, is switched off or is skipped by
policy; when the workflow does not open the gate it restores an unchanged write and reports the unmet
checks and hold reasons. ``check`` runs every check and writes nothing. It never commits, merges or hands off.

``DirectAcceptProposalUseCase`` is ``devkit spec proposal accept``: it keeps only the ``direct`` and ``repair`` forms
and refuses a call without ``direct`` (``SPEC_PROPOSAL_ACCEPT_REFUSED``) before anything is written, its fix naming
``accept-plan`` for a proposal in review and ``--direct`` for a draft (``ADR-retire-host-less-topology``).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from devkit.advisory import AdvisoryError
from devkit_agt.features.workflow import (
    UnitRef,
    Workspace,
    load_decisions,
    load_envelopes,
    new_decision,
    record_answer,
    write_decision,
)
from devkit_core.base.errors import ArgumentError
from devkit_core.base.usecase import BaseUseCase
from devkit_core.core import FrontmatterError, atomic_write_bytes
from devkit_core.core.frontmatter import parse
from devkit_dist.base.docs_layout import check_docs_root
from devkit_dist.base.invocation import AGENT_INVOCATION as DEVKIT

from devkit_spec.base.axes import DEFAULT_TASK_KIND, TASK_KINDS
from devkit_spec.base.branches import PLANNING_PREFIX
from devkit_spec.base.errors import (
    ProposalAcceptRefusedError,
    ProposalApprovalStaleError,
    ProposalGateNotOpenError,
    ProposalInvalidError,
    ProposalNotEligibleError,
    ProposalNotFoundError,
    ProposalPolicyNotAutoError,
    ProposalWrongWorktreeError,
)
from devkit_spec.base.units import proposal_anchor
from devkit_spec.features.policy import require_sdd
from devkit_spec.features.policy.repositories.branches import base_checkout_problem, checkout
from devkit_spec.features.policy.usecases.approvals import approval_policy
from devkit_spec.features.proposals.services.adoption import require_formal
from devkit_spec.features.proposals.services.status import accepted_text
from devkit_spec.features.proposals.usecases.handoff import (
    ACCEPT_GATE,
    ACCEPTED,
    NEEDS_DECOMPOSE,
    TASK_KIND,
    proposal_gates,
)
from devkit_spec.features.proposals.usecases.scaffold import PROPOSAL_FILE, require_slug
from devkit_spec.features.proposals.usecases.specs import text_value

PLANNING, DIRECT, REPAIR = "planning", "direct", "repair"
ACTOR = "user"
"""User authority is recorded explicitly; policy authority requires owning plan-accept=auto."""
DRAFT, REVIEWING, REJECTED = "draft", "reviewing", "rejected"
SUPERSEDES = "supersedes"
WORKER = "worker"


@dataclass(frozen=True)
class AcceptResult:
    """What ``AcceptProposalUseCase`` checked or wrote; paths are workspace-relative.

    ``status`` is the proposal's status after the command (its current one under ``checked``), ``decision`` the
    ``gate:plan-accept`` record written (``None`` under ``checked``), ``pending`` the conditions a ``checked`` run
    reports as still to be recorded before the acceptance; retained for result compatibility.
    """

    proposal: str
    path: str
    form: str
    status: str
    checked: bool
    decision: str | None = None
    pending: tuple[str, ...] = field(default_factory=tuple)

    @property
    def eligible(self) -> bool:
        """Whether the acceptance would run now: a check with pending conditions would be refused by the real run."""
        return not self.pending

    def to_dict(self) -> dict[str, object]:
        return {
            "proposal": self.proposal,
            "path": self.path,
            "form": self.form,
            "status": self.status,
            "checked": self.checked,
            "eligible": self.eligible,
            "decision": self.decision,
            "pending": list(self.pending),
        }


def _accept_plan_command(slug: str, by: str) -> str:
    """The exact composed Planning acceptance of ``slug``, run from the base checkout."""
    return f"`{DEVKIT} spec proposal accept-plan {slug} --by {by} --mode accept_only`"


def _direct_command(slug: str, by: str) -> str:
    """The exact direct acceptance of ``slug``; the eligibility reason follows ``--note``."""
    return f"`{DEVKIT} spec proposal accept {slug} --by {by} --direct --note`"


def _form(slug: str, status: str, direct: bool, recorded: bool, rel: str, by: str = ACTOR) -> str:
    """The form the status and ``direct`` select; ``ProposalAcceptRefusedError`` for any other combination."""
    if status == REVIEWING and not direct:
        return PLANNING
    if status == DRAFT and direct:
        return DIRECT
    if status == ACCEPTED and direct and not recorded:
        return REPAIR
    if status == DRAFT:
        reason, fix = (
            "is a draft",
            f"Accept an eligible draft on the base checkout with {_direct_command(slug, by)} and the eligibility reason"
            " as the note, or run Planning",
        )
    elif status == REVIEWING:
        reason, fix = (
            "is in review",
            f"Once Planning is done, accept it from the base checkout with {_accept_plan_command(slug, by)}",
        )
    elif status == ACCEPTED and recorded:
        reason, fix = "is accepted and its gate:plan-accept is recorded", "Nothing to accept: hand it off"
    elif status == ACCEPTED:
        reason, fix = (
            "is accepted without its gate:plan-accept record",
            "Repair it with --direct on the base checkout, after the user's explicit acceptance",
        )
    elif status == REJECTED:
        reason, fix = (
            "is rejected",
            "A rejected proposal is never accepted; remove it with the rejection procedure (the spec skill's"
            " references/proposal-rejection.md)",
        )
    else:
        reason, fix = f"has status {status or '-'}", "Correct the proposal's status (draft, reviewing, accepted)"
    raise ProposalAcceptRefusedError(
        f"PROP-{slug} {reason}; {'--direct' if direct else 'the planning form'} does not accept it",
        target_files=[rel],
        fix=fix,
    )


def _direct_conditions(
    root: Path, bundle: Path, meta: dict[str, Any], form: str, workspace: Workspace, unit: UnitRef
) -> list[str]:
    """Every failed blocking condition of a direct acceptance or repair, in a fixed order."""
    failed: list[str] = []
    if meta.get(NEEDS_DECOMPOSE) is True:
        failed.append(f"{NEEDS_DECOMPOSE}: true (Backlog splits it first)")
    if meta.get(SUPERSEDES):
        failed.append(
            f"{SUPERSEDES}: {text_value(meta.get(SUPERSEDES))} (a supersede decides its direction in Planning)"
        )
    kind = meta.get(TASK_KIND, DEFAULT_TASK_KIND)
    if not (isinstance(kind, str) and kind.strip() in TASK_KINDS):
        failed.append(f"{TASK_KIND} {kind!r} is not one of {' | '.join(TASK_KINDS)}")
    hold = workspace.evaluate_unit(unit, lint=False).hold
    failed += [f"envelope hold: {line}" for line in hold.reasons()]
    if form == REPAIR and load_envelopes(bundle).by_kind.get(WORKER):
        failed.append("a worker envelope exists: Planning ran, so a missing record is not repaired")
    if (problem := base_checkout_problem(root)) is not None:
        failed.append(problem)
    return failed


def _not_eligible_fix(slug: str) -> str:
    """The ``ProposalNotEligibleError`` fix with this proposal's exact commands."""
    return (
        f"Report the conditions to the user; on the user's decision resolve them and rerun, or start Planning "
        f"on {PLANNING_PREFIX}{slug} (`{DEVKIT} worktree start {PLANNING_PREFIX}{slug}`). Never edit the status or the "
        "gate records by hand"
    )


def _note(meta: dict[str, Any], form: str, reason: str) -> str:
    """The recorded note: the given one for the Planning form, the stated direct acceptance otherwise."""
    if form == PLANNING:
        return reason
    kind = text_value(meta.get(TASK_KIND)) or DEFAULT_TASK_KIND
    return f"direct acceptance, Planning skipped: {reason}; task_kind {kind} confirmed"


def _require_current(path: Path, expected: bytes, rel: str) -> None:
    """Compare the affected anchor just before a write. This does not serialize concurrent editors."""
    if path.is_symlink() or not path.is_file() or path.read_bytes() != expected:
        raise ProposalApprovalStaleError(
            f"{rel} changed during acceptance. The newer state was kept",
            target_files=[rel],
            fix="Reread the proposal and gate records and reconsider acceptance before retrying",
        )


def _write_status(path: Path, original: bytes, rel: str) -> bytes:
    text = original.decode("utf-8")
    try:
        updated = accepted_text(text)
    except ValueError as exc:
        raise ProposalInvalidError(f"{rel} has no status line to change", target_files=[rel]) from exc
    result = updated.encode("utf-8")
    _require_current(path, original, rel)
    atomic_write_bytes(path, result)
    return result


def _not_open_details(workspace: Workspace, unit: UnitRef, exc: AdvisoryError) -> list[str]:
    """The workflow's reasons the gate did not open: its unmet checks and hold reasons, then the engine's code."""
    details: list[str] = []
    try:
        evaluation = workspace.evaluate_unit(unit, lint=False)
    except AdvisoryError as error:
        details.append(f"evaluation failed ({error.code}): {error.message}")
    else:
        stage = evaluation.stage.id if evaluation.stage is not None else "complete"
        details += [f"unmet at {stage}: {check.name}" for check in evaluation.unmet]
        details += [f"hold: {line}" for line in evaluation.hold.reasons()]
    details.append(f"{exc.code}: {exc.message}")
    return details


class AcceptProposalUseCase(BaseUseCase):
    """Application entrypoint for accept proposal."""

    def execute(
        self,
        root: Path,
        slug: str,
        *,
        by: str,
        note: str = "",
        direct: bool = False,
        check: bool = False,
        task_context: str | None = None,
    ) -> AcceptResult:
        """Accept proposal ``slug`` under the workspace ``root`` for the recorded authority (see the module docstring).

        Raises, before writing anything: ``ArgumentError`` (``by`` other than ``user`` or ``policy``; ``direct``
        without a non-blank ``note``), ``ProposalPolicyNotAutoError`` (``policy`` while the owning ``plan-accept`` is
        not ``auto``), ``ProposalSlugError``, ``ProposalNotFoundError``, ``ProposalInvalidError``,
        ``ProposalAcceptRefusedError`` (a form the status does not allow, a single-file or unbound proposal),
        ``ProposalWrongWorktreeError`` (the Planning form off ``plan-<slug>``) and ``ProposalNotEligibleError`` (every
        failed direct condition in its details; with ``check`` those conditions are returned as ``pending`` instead). After writing the status: ``ProposalGateNotOpenError``, with the status
        restored unless the anchor changed (then ``ProposalApprovalStaleError`` preserves it).
        """
        require_sdd(root, task_context=task_context)
        if by not in {ACTOR, "policy"}:
            raise ArgumentError(
                f"--by {by!r}: expected user or policy",
                target_files=["--by"],
                fix="Use user for explicit acceptance or policy when owning policy delegates plan-accept",
            )
        policy = approval_policy(root, "plan-accept")
        if by == "policy" and policy != "auto":
            raise ProposalPolicyNotAutoError(
                f"--by policy cannot accept PROP-{slug.strip().removeprefix('PROP-')}: the owning plan-accept policy "
                f"is {policy}, not auto"
            )
        reason = note.strip()
        if direct and not reason:
            raise ArgumentError(
                "--note is required with --direct: the reason the draft was eligible",
                target_files=["--note"],
                fix="Pass --note with the reason the direction leaves nothing to compare",
            )
        root = root.resolve()
        slug = require_slug(slug.strip().removeprefix("PROP-"))
        check_docs_root(root / "docs")
        path = proposal_anchor(root, slug)
        if path.name != PROPOSAL_FILE:
            if path.is_file():
                raise ProposalAcceptRefusedError(
                    f"PROP-{slug} is a single-file proposal, which has no gate records",
                    target_files=[path.relative_to(root).as_posix()],
                    fix="Its acceptance is its status line alone: after the user's explicit acceptance set status: "
                    "accepted by hand",
                )
            raise ProposalNotFoundError(f"proposal PROP-{slug} not found", target_files=[f"PROP-{slug}"])
        bundle = path.parent
        rel = path.relative_to(root).as_posix()
        try:
            original = path.read_bytes()
            meta: dict[str, Any] = parse(original.decode("utf-8")).data or {}
        except (OSError, UnicodeDecodeError) as exc:
            raise ProposalInvalidError(f"{rel} cannot be read: {exc}", target_files=[rel]) from exc
        except FrontmatterError as exc:
            raise ProposalInvalidError(f"{rel}: {exc.message}", target_files=[rel]) from exc
        require_formal(root, path)
        workflow = text_value(meta.get("workflow"))
        if not workflow:
            raise ProposalAcceptRefusedError(
                f"PROP-{slug} is not bound to a workflow, so it has no gate records",
                target_files=[rel],
                fix=f"Bind it with {DEVKIT} workflow bind --unit {bundle.relative_to(root).as_posix()} --workflow sdd-proposal and rerun, or, after the "
                "user's explicit acceptance, set status: accepted by hand (an unbound proposal's acceptance is its status)",
            )
        status = text_value(meta.get("status")).lower()
        gates = {gate.request for gate in proposal_gates(bundle, workflow)}
        form = _form(slug, status, direct, ACCEPT_GATE in gates, rel, by)
        workspace = Workspace(root, lint=None, ancestor=None)
        unit = workspace.resolve_unit(bundle.relative_to(root).as_posix())
        if form == PLANNING:
            found = checkout(root)
            expected = f"{PLANNING_PREFIX}{slug}"
            if found is not None and found[1] != expected:
                raise ProposalWrongWorktreeError(
                    f"the Planning acceptance of PROP-{slug} runs on branch {expected}, not on"
                    f" {found[1] or '- (detached HEAD)'}",
                    target_files=[rel],
                    fix=f"The planning form runs in the checkout of {expected}: accept it from the base checkout with"
                    f" {_accept_plan_command(slug, by)}; accept an eligible draft with --direct",
                )
        else:
            blocking = _direct_conditions(root, bundle, meta, form, workspace, unit)
            if blocking and check:
                # The check answers negatively instead of refusing: eligible=no with the conditions, exit 1.
                return AcceptResult(f"PROP-{slug}", rel, form, status, True, pending=tuple(blocking))
            if blocking:
                raise ProposalNotEligibleError(
                    f"PROP-{slug} is not eligible for a direct acceptance ({form})",
                    *(f"blocking: {item}" for item in blocking),
                    target_files=[rel],
                    fix=_not_eligible_fix(slug),
                )
        if check:
            return AcceptResult(f"PROP-{slug}", rel, form, status, True)

        recorded = _note(meta, form, reason)
        if form == REPAIR:
            _require_current(path, original, rel)
            written = None
        else:
            written = _write_status(path, original, rel)
        try:
            if workspace.config.policy("plan-accept") == "auto":
                evaluation = workspace.evaluate_unit(unit, lint=False)
                if evaluation.errors or evaluation.hold.reasons() or not evaluation.complete:
                    raise ProposalGateNotOpenError("automatic acceptance still requires completed Planning checks")
                decision = write_decision(
                    unit.dir,
                    new_decision(
                        load_decisions(unit.dir),
                        ACCEPT_GATE,
                        "accept",
                        workflow=unit.doc.id,
                        stage="direction-handoff",
                        note=recorded,
                        by=by,
                    ),
                )
            else:
                decision = record_answer(workspace, unit, ACCEPT_GATE, "accept", note=recorded, by=by, lint=False)
        except BaseException as exc:
            # Restore only our own status change, even if gathering gate details fails.
            try:
                details = _not_open_details(workspace, unit, exc) if isinstance(exc, AdvisoryError) else []
            finally:
                if written is not None:
                    _require_current(path, written, rel)
                    atomic_write_bytes(path, original)
            if not isinstance(exc, AdvisoryError):
                raise
            undone = "nothing was recorded" if form == REPAIR else "the status was restored"
            raise ProposalGateNotOpenError(
                f"{ACCEPT_GATE} of PROP-{slug} is not open; {undone}",
                *details,
                target_files=[rel],
            ) from exc
        return AcceptResult(
            f"PROP-{slug}",
            rel,
            form,
            ACCEPTED,
            False,
            decision=f"{bundle.relative_to(root).as_posix()}/{decision.file}",
        )


class DirectAcceptProposalUseCase(BaseUseCase):
    """Application entrypoint of ``devkit spec proposal accept``: only the ``direct`` and ``repair`` forms."""

    def execute(
        self,
        root: Path,
        slug: str,
        *,
        by: str,
        note: str = "",
        direct: bool = False,
        check: bool = False,
        task_context: str | None = None,
    ) -> AcceptResult:
        """Run ``AcceptProposalUseCase`` with ``direct``; without it refuse before reading further or writing.

        Raises ``ProposalAcceptRefusedError`` without ``direct``: for a proposal in review its fix names
        ``accept-plan``, for a draft ``--direct`` with a note; everything else as ``AcceptProposalUseCase``.
        """
        if not direct:
            require_sdd(root, task_context=task_context)
            name = require_slug(slug.strip().removeprefix("PROP-"))
            status = _status(root.resolve(), name)
            raise ProposalAcceptRefusedError(
                f"PROP-{name}: accept takes --direct only; a proposal in review is accepted with accept-plan",
                *([f"status: {status}"] if status else []),
                target_files=["--direct"],
                fix=_without_direct_fix(name, status, by),
            )
        return AcceptProposalUseCase().execute(
            root, slug, by=by, note=note, direct=True, check=check, task_context=task_context
        )


def _status(root: Path, slug: str) -> str:
    """The proposal's status, ``""`` when it cannot be read (the refusal does not depend on it)."""
    path = proposal_anchor(root, slug)
    try:
        meta = parse(path.read_text(encoding="utf-8")).data or {}
    except (OSError, UnicodeDecodeError, FrontmatterError):
        return ""
    return text_value(meta.get("status")).lower()


def _without_direct_fix(slug: str, status: str, by: str) -> str:
    """The fix of ``accept`` without ``--direct``, by the proposal's status."""
    if status == REVIEWING:
        return f"Once Planning is done, accept it from the base checkout with {_accept_plan_command(slug, by)}"
    if status == DRAFT:
        return (
            f"Accept an eligible draft on the base checkout with {_direct_command(slug, by)} and the eligibility"
            " reason as the note, or run Planning"
        )
    return (
        f"After Planning run {_accept_plan_command(slug, by)} from the base checkout; accept an eligible draft, or "
        "repair an accepted proposal without its gate:plan-accept record, with --direct --note on the base checkout"
    )
