"""Backlog guard: Backlog changes only a draft proposal whose Planning has not started.

Planning runs on ``plan-<slug>``; while that branch exists (locally or fetched from a remote) the proposal is
reviewed there, and Backlog must not edit, split or delete the base's copy. Backlog edits proposals by hand, so the
guard is a command an agent runs before each such change (``devkit spec proposal check``).
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from devkit.advisory import ExitCode
from devkit_core.base.usecase import BaseUseCase
from devkit_core.core import FrontmatterError
from devkit_core.core.frontmatter import parse
from devkit_dist.base.invocation import AGENT_INVOCATION as DEVKIT

from devkit_spec.base.errors import ProposalInPlanningError, ProposalNotFoundError
from devkit_spec.base.units import proposal_anchor, proposal_unit
from devkit_spec.features.policy.repositories.branches import planning_branches
from devkit_spec.features.proposals.services.adoption import require_formal
from devkit_spec.features.proposals.usecases.scaffold import require_slug


@dataclass(frozen=True)
class BacklogCheck:
    id: str
    path: str
    status: str

    def to_dict(self) -> dict[str, object]:
        return {"id": self.id, "path": self.path, "status": self.status, "editable": True}


class CheckBacklogUseCase(BaseUseCase):
    """Application entrypoint for check backlog editable."""

    def execute(self, root: Path, raw_slug: str, *, decomposition: bool = False) -> BacklogCheck:
        """The draft proposal ``raw_slug`` when Backlog may change it; ``ProposalInPlanningError`` while its
        ``plan-<slug>`` exists or once it left ``draft``, ``ProposalNotFoundError`` when there is none."""
        slug = require_slug(raw_slug.strip().removeprefix("PROP-"))
        anchor = proposal_anchor(root, slug)
        rel = anchor.relative_to(root).as_posix()
        if not anchor.is_file():
            missing = f"{proposal_unit(root, slug)}/proposal.md"
            raise ProposalNotFoundError(
                f"PROP-{slug} has no proposal: neither {missing} nor {rel} exists", target_files=[missing]
            )
        try:
            status = str((parse(anchor.read_text("utf-8")).data or {}).get("status") or "")
        except (FrontmatterError, OSError, UnicodeError):
            status = ""
        recovery = (
            "Have the Host arrange an authorized return to draft Backlog for decomposition; preserve Planning evidence,"
            " close open questions and commit needs_decompose: true; integrate the return under existing approval"
            " policy and remove local/fetched Planning branch blockers before running"
            f" `{DEVKIT} spec proposal check {slug}` and retrying --decomposed-from from Backlog"
        )
        # The check's negative answer exits 1; refusing a decomposition write cannot do its job (2).
        answer = ExitCode.ERROR if decomposition else ExitCode.FINDINGS
        branch = planning_branches(root).get(slug)
        if branch is not None:
            raise ProposalInPlanningError(
                f"PROP-{slug} is in Planning on {branch}; Backlog does not edit, split or delete it",
                target_files=[rel],
                exit_code=answer,
                fix=recovery
                if decomposition
                else f"Change it on {branch} as part of its Planning, or wait until that branch is merged and removed;"
                " a rejection alone deletes the draft on the base and discards that branch (the spec skill's"
                " references/proposal-rejection.md)",
            )
        if status != "draft":
            raise ProposalInPlanningError(
                f"PROP-{slug} is {status or 'without a status'}, not draft; Backlog changes only a draft whose Planning has"
                " not started",
                target_files=[rel],
                exit_code=answer,
                fix=recovery
                if decomposition
                else "Leave it to its Planning or its Development; a rejection discards the Planning branch, and a"
                " legacy rejected proposal is removed with the same procedure (the spec skill's"
                " references/proposal-rejection.md)",
            )
        require_formal(root, anchor)
        return BacklogCheck(f"PROP-{slug}", rel, status)
