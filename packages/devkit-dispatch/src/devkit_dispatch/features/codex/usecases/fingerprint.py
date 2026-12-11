"""Fingerprint one workspace."""

from __future__ import annotations

from pathlib import Path

from devkit_core.base.usecase import BaseUseCase

from devkit_dispatch.features.codex.repositories import fingerprint
from devkit_dispatch.features.codex.services import arguments


class FingerprintUseCase(BaseUseCase):
    """The resolved ``workdir`` and its fingerprint (``not-git`` outside Git); ``CODEX_GIT_FAILED`` gives none."""

    def execute(self, workdir: str | Path) -> tuple[Path, str]:
        resolved = arguments.check_workdir(workdir)
        return resolved, fingerprint.workspace_fingerprint(resolved)
