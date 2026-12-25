"""List recorded task boundaries with their observed worktree state (``devkit adaptive boundary list``)."""

from pathlib import Path
from typing import Any

from devkit_core.base.errors import GitError
from devkit_core.base.usecase import BaseUseCase

from devkit_adaptive.base.errors import RevisionUnresolved
from devkit_adaptive.features.boundary.models.record import BoundaryRecord, Result
from devkit_adaptive.features.boundary.repositories import git
from devkit_adaptive.features.boundary.repositories.records import Records
from devkit_adaptive.features.boundary.services.audit import changes
from devkit_adaptive.features.boundary.usecases.workspace import invalid_notice
from devkit_adaptive.features.extensions.repositories.worktree import repository


def _observed(repo: Path, record: BoundaryRecord) -> dict[str, Any]:
    """Facts of the recorded worktree only: present or missing, HEAD, commits since and dirty paths; no liveness."""
    tree = git.worktree_present(repo, Path(record.worktree))
    if tree is None:
        return {"worktree_state": "missing", "current_head": None, "commits": None, "dirty": None}
    try:
        found = changes(tree, record)
    except (GitError, RevisionUnresolved):
        # An unborn HEAD or an unreadable worktree: report it present and keep listing.
        return {"worktree_state": "present", "current_head": None, "commits": None, "dirty": None}
    return {
        "worktree_state": "present",
        "current_head": found.head,
        "commits": found.commits if found.descendant else None,
        "dirty": len(found.uncommitted),
    }


class ListBoundariesUseCase(BaseUseCase):
    """``execute(root) -> Result``: each parseable record with its observed state; each unparseable one is an
    ``ADAPTIVE_BOUNDARY_RECORD_INVALID`` notice."""

    def execute(self, root: Path) -> Result:
        repo = repository(root)
        records, invalid = Records(repo).read_all()
        return Result(
            {"boundaries": [{**record.to_dict(), "observed": _observed(repo, record)} for record in records]},
            [invalid_notice(item) for item in invalid],
        )
