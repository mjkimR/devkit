"""Remove proposal directories a handoff left empty in another checkout.

A handoff deletes the proposal bundle in the worktree it runs in. When that branch is merged into the base checkout,
Git removes the tracked files there but leaves the directories (``decisions/``, ``materials/``) behind. A directory
holding no file at any depth is removed; any file, tracked or not, keeps its directory, so nothing is ever deleted
but empty directories (``devkit_core.core.remove_empty_tree``; symbolic links count as files).
"""

from __future__ import annotations

from pathlib import Path

from devkit_core.base.usecase import BaseUseCase
from devkit_core.core import remove_empty_tree
from devkit_dist.base.docs_layout import check_docs_root
from devkit_docs.base.layout import PROPOSALS

from devkit_spec.features.proposals.usecases.scaffold import require_slug


class PruneProposalsUseCase(BaseUseCase):
    """Application entrypoint for prune proposals."""

    def execute(self, root: Path, slug: str | None = None, *, approved: tuple[str, ...] | None = None) -> list[str]:
        """Remove empty ``PROP-<slug>/`` trees (every ``PROP-*`` one without ``slug``); return them."""
        check_docs_root(root / "docs")
        pattern = f"PROP-{require_slug(slug)}" if slug is not None else "PROP-*"
        candidates = sorted((root / PROPOSALS).glob(pattern))
        removed = []
        for path in candidates:
            relative = path.relative_to(root).as_posix()
            if (approved is None or relative in approved) and remove_empty_tree(path):
                removed.append(relative)
        return removed
