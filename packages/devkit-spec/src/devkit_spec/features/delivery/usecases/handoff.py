"""Complete a proposal handoff and its optional worktree scope registration."""

from dataclasses import dataclass
from datetime import date
from pathlib import Path

from devkit.advisory import AdvisoryError
from devkit_core.base.usecase import BaseUseCase

from devkit_spec.features.proposals import HandoffResult, handoff_proposal
from devkit_spec.features.scope import Registered, auto_register


@dataclass(frozen=True)
class CompletedHandoff:
    """The original proposal result, optional registration and their combined advisories."""

    handoff: HandoffResult
    registered: Registered | None
    notices: list[AdvisoryError]


class HandoffProposalUseCase(BaseUseCase):
    """Application entrypoint for handoff and register."""

    def execute(
        self, root: Path, slug: str, *, today: date | None = None, task_context: str | None = None
    ) -> CompletedHandoff:
        """Hand off first, then register the new spec and merge its notices exactly once.

        A failed registration leaves a successful handoff without a scope record and only a verbose diagnostic.
        """
        handed = handoff_proposal(root, slug, today=today, task_context=task_context)
        registered = auto_register(root, handed.dir)
        return CompletedHandoff(handed, registered, handed.notices)
