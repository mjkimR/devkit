"""Validate the adaptive extensions and report every finding in one run (``devkit adaptive extensions check``)."""

from __future__ import annotations

from pathlib import Path

from devkit_core.base.usecase import BaseUseCase

from devkit_adaptive.features.extensions.models.schema import Resolution
from devkit_adaptive.features.extensions.services.resolution import resolve
from devkit_adaptive.features.extensions.usecases.resolve import workspace


class CheckExtensionsUseCase(BaseUseCase):
    """``execute(root, bundle=None, resolve_commands=False) -> Resolution``: every ``ADAPTIVE_EXTENSION_INVALID`` and
    ``ADAPTIVE_EXTENSION_CONFLICT`` finding (and, with ``resolve_commands``, ``ADAPTIVE_COMMAND_UNRESOLVED``) of the
    sources ``ResolveExtensionsUseCase`` reads, with the merged extensions unless a conflict prevents them."""

    def execute(self, root: Path | None, bundle: Path | None = None, resolve_commands: bool = False) -> Resolution:
        return resolve(workspace(root, bundle), resolve_commands=resolve_commands)
