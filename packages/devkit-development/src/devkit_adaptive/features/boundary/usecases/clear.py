"""Remove one task's boundary record (``devkit adaptive boundary clear``)."""

from pathlib import Path

from devkit_core.base.usecase import BaseUseCase

from devkit_adaptive.base.errors import BoundaryUnknown
from devkit_adaptive.features.boundary.models.record import Result
from devkit_adaptive.features.boundary.repositories.records import Invalid, Records
from devkit_adaptive.features.boundary.services.scope import task_id
from devkit_adaptive.features.boundary.usecases.workspace import invalid_notice
from devkit_adaptive.features.extensions.repositories.worktree import repository


class ClearBoundaryUseCase(BaseUseCase):
    """``execute(root, task) -> Result``: remove exactly the record of ``task``; an unparseable record is removed
    too, with an ``ADAPTIVE_BOUNDARY_RECORD_INVALID`` notice. ``ADAPTIVE_BOUNDARY_UNKNOWN`` when there is none."""

    def execute(self, root: Path, task: str) -> Result:
        task_id(task)
        records = Records(repository(root))
        notices = []
        try:
            records.read(task)
        except FileNotFoundError:
            raise BoundaryUnknown(f"no boundary record for task {task}") from None
        except Invalid as exc:
            notices.append(invalid_notice(exc))
        if not records.remove(task):
            raise BoundaryUnknown(f"no boundary record for task {task}")
        return Result({"cleared": task}, notices)
