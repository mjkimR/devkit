"""List the live Codex runs of the current user."""

from __future__ import annotations

from pathlib import Path

from devkit_core.base.usecase import BaseUseCase

from devkit_dispatch.features.codex.models.status import RunStatus
from devkit_dispatch.features.codex.repositories import state
from devkit_dispatch.features.codex.services import arguments


class ListRunsUseCase(BaseUseCase):
    """The live runs in the state directory, oldest first; only those of ``workdir`` when it is given.

    A run whose process ended is not listed (its stale status file is removed).
    """

    def execute(self, workdir: str | Path | None = None) -> list[RunStatus]:
        workspace = arguments.check_workdir(workdir) if workdir is not None else None
        return state.live_runs(state.state_dir(create=False), workspace)
