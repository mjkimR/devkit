"""Record one task's boundary (``devkit adaptive boundary snapshot``)."""

from pathlib import Path

from devkit_core.base.usecase import BaseUseCase

from devkit_adaptive.base.errors import BoundaryExists
from devkit_adaptive.features.boundary.models.record import BoundaryRecord, Result
from devkit_adaptive.features.boundary.repositories import git
from devkit_adaptive.features.boundary.repositories.records import Records
from devkit_adaptive.features.boundary.services.audit import dirty_at_assign
from devkit_adaptive.features.boundary.services.scope import normalize, task_id
from devkit_adaptive.features.boundary.usecases.workspace import repository, timestamp


class SnapshotBoundaryUseCase(BaseUseCase):
    """``execute(root, task, scope, commit=False, worktree=None, replace=False) -> Result``: record the worktree
    (default: the one containing ``root``), its HEAD, the normalized ``scope``, the commit authority and the digest of
    each path dirty now, by atomic replace under the common Git directory. Writes no tracked file, index or status."""

    def execute(
        self,
        root: Path,
        task: str,
        scope: list[str],
        commit: bool = False,
        worktree: str | None = None,
        replace: bool = False,
    ) -> Result:
        task_id(task)
        repo = repository(root)
        tree = git.require_worktree(repo, Path(worktree) if worktree else repo)
        prefixes = normalize(tree, scope)
        records = Records(repo)
        if records.exists(task) and not replace:
            raise BoundaryExists(f"task {task} already has a boundary record")
        record = BoundaryRecord(
            task=task,
            worktree=str(tree),
            head=git.head(tree),
            scope=tuple(prefixes),
            commit=commit,
            dirty_at_assign=dirty_at_assign(tree, git.dirty(tree)),
            recorded_at=timestamp(),
        )
        records.write(record)
        return Result({"boundary": record.to_dict()})
