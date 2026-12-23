"""Public read use case: the resolved adaptive extensions of a project or of one unsynced bundle source.

Later kernel features read the merged result through ``ResolveExtensionsUseCase`` only: ``boundary audit`` its
``hub_only`` prefixes, ``plan`` its checks, roles, gates and ``docs_ignore`` prefixes, ``context check`` its
``headings``.
"""

from __future__ import annotations

from pathlib import Path

from devkit_core.base.usecase import BaseUseCase

from devkit_adaptive.base.errors import ExtensionsRefused
from devkit_adaptive.features.extensions.models.schema import Extensions
from devkit_adaptive.features.extensions.repositories.sources import Workspace, bundle_workspace, project_workspace
from devkit_adaptive.features.extensions.services.resolution import resolve


def workspace(root: Path | None, bundle: Path | None) -> Workspace:
    """The sources of ``bundle`` (an unsynced bundle source directory) when given, else of the project at ``root``."""
    if bundle is not None:
        return bundle_workspace(bundle)
    if root is None:
        raise ValueError("a project root or a bundle source directory is required")
    return project_workspace(root)


class ResolveExtensionsUseCase(BaseUseCase):
    """Resolve the extensions every kernel command reads.

    ``execute(root, bundle=None) -> Extensions``:

    - ``bundle`` given: read only ``<bundle>/bundle.toml`` and ``<bundle>/adaptive/extension.toml``; ``root`` is not
      read and may be ``None``; printed paths are ``<bundle>/<bundle-relative path>``.
    - otherwise: read the installation receipt of the project at ``root`` (each selected bundle's deployed
      ``adaptive/extension.toml``, an override included) and its ``[tool.devkit-adaptive]`` table; printed paths are
      project-relative. A root that is no devkit project yields the five kernel roles alone.

    The result lists the kernel roles, then each bundle's entries by bundle name in file order, then the project's,
    with the project's ``disable`` applied. Each ``Check`` carries its mapped ``argv`` and its ``source``.

    Raises ``ExtensionsRefused`` (exit ``1``) whose ``findings`` hold every ``ADAPTIVE_EXTENSION_INVALID`` and
    ``ADAPTIVE_EXTENSION_CONFLICT`` finding when the extensions are invalid, ``ArgumentError`` for an unusable
    ``bundle`` directory and ``ReceiptError`` for an unreadable receipt.
    """

    def execute(self, root: Path | None, bundle: Path | None = None) -> Extensions:
        resolution = resolve(workspace(root, bundle))
        if resolution.extensions is None or resolution.findings:
            raise ExtensionsRefused(resolution.findings)
        return resolution.extensions
