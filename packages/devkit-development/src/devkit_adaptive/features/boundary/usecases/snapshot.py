"""Record one task's boundary (``devkit adaptive boundary snapshot``)."""

from pathlib import Path

from devkit.advisory import AdvisoryError
from devkit_core.base.usecase import BaseUseCase
from devkit_dist.base.invocation import devkit_command

from devkit_adaptive.base.errors import BoundaryExists, BoundaryRecordInvalid
from devkit_adaptive.features.boundary.models.record import BoundaryRecord, Result
from devkit_adaptive.features.boundary.repositories import git
from devkit_adaptive.features.boundary.repositories.records import Invalid, Records
from devkit_adaptive.features.boundary.services.audit import dirty_at_assign
from devkit_adaptive.features.boundary.services.scope import normalize, task_id
from devkit_adaptive.features.boundary.usecases.workspace import timestamp
from devkit_adaptive.features.extensions.repositories.worktree import repository


class SnapshotBoundaryUseCase(BaseUseCase):
    """``execute(root, task, scope=None, commit=None, worktree=None, replace=False) -> Result``: record the worktree
    (default: the one containing ``root``), its HEAD, the normalized ``scope``, the commit authority (default: not
    granted) and the digest of each path dirty now, by atomic replace under the common Git directory. Writes no
    tracked file, index or status.

    With ``replace`` and a readable record of ``task``, the new record keeps each of ``worktree``, ``scope`` and
    ``commit`` the call leaves unset and always keeps ``dirty_at_assign``; ``head`` is read again from the record's
    worktree and ``recorded_at`` is new. An unreadable record keeps nothing and adds an
    ``ADAPTIVE_BOUNDARY_RECORD_INVALID`` warning. Without a kept scope, an empty ``scope`` is ``ArgumentError``."""

    def execute(
        self,
        root: Path,
        task: str,
        scope: list[str] | None = None,
        commit: bool | None = None,
        worktree: str | None = None,
        replace: bool = False,
    ) -> Result:
        task_id(task)
        repo = repository(root)
        records = Records(repo)
        kept, notices = self._kept(records, task, replace)
        location = worktree if worktree is not None else (kept.worktree if kept else None)
        tree = git.require_worktree(repo, Path(location) if location else repo)
        prefixes = list(kept.scope) if kept and not scope else normalize(tree, scope or [])
        record = BoundaryRecord(
            task=task,
            worktree=str(tree),
            head=git.head(tree),
            scope=tuple(prefixes),
            commit=commit if commit is not None else (kept.commit if kept else False),
            dirty_at_assign=dict(kept.dirty_at_assign) if kept else dirty_at_assign(tree, git.dirty(tree)),
            recorded_at=timestamp(),
        )
        records.write(record)
        return Result({"boundary": record.to_dict()}, notices)

    @staticmethod
    def _kept(records: Records, task: str, replace: bool) -> tuple[BoundaryRecord | None, list[AdvisoryError]]:
        """The existing record a replace keeps fields of, or ``None`` with a warning when it cannot be parsed;
        ``BoundaryExists`` when a record exists and ``replace`` is not given."""
        if not records.exists(task):
            return None, []
        if not replace:
            raise BoundaryExists(f"task {task} already has a boundary record")
        try:
            return records.read(task), []
        except FileNotFoundError:
            return None, []  # removed since the existence check
        except Invalid as exc:
            return None, [
                BoundaryRecordInvalid(
                    f"boundary record of task {task} cannot be parsed: {exc.reason}; no field was kept, so the record "
                    "is written from the arguments alone",
                    target_files=[str(exc.path)],
                    fix=f"Check the recorded worktree, scope and commit authority with "
                    f"{devkit_command('adaptive boundary list')} and restate any that differ with "
                    f"{devkit_command('adaptive boundary snapshot --replace')}",
                )
            ]
