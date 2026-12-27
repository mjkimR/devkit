"""Check the local proposal status before a manual Backlog change."""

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
        """Allow Backlog changes only for a formal draft in this checkout."""
        slug = require_slug(raw_slug.strip().removeprefix("PROP-"))
        anchor = proposal_anchor(root, slug)
        rel = anchor.relative_to(root).as_posix()
        if not anchor.is_file():
            missing = f"{proposal_unit(slug)}/proposal.md"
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
            " policy before running"
            f" `{DEVKIT} spec proposal check {slug}` and retrying --decomposed-from from Backlog"
        )
        # The check's negative answer exits 1; refusing a decomposition write cannot do its job (2).
        answer = ExitCode.ERROR if decomposition else ExitCode.FINDINGS
        if status != "draft":
            raise ProposalInPlanningError(
                f"PROP-{slug} is {status or 'without a status'}, not draft; Backlog changes only a draft",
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
