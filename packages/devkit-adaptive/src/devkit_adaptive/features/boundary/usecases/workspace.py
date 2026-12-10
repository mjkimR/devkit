"""Resolve the command's Git repository and its boundary records; no approach value is read."""

from datetime import UTC, datetime
from pathlib import Path

from devkit.advisory import ExitCode, Level
from devkit_dist.base.invocation import devkit_command
from devkit_dist.features.project.repositories.project import git_toplevel

from devkit_adaptive.base.errors import BoundaryRecordInvalid, BoundaryUnknown, RepositoryUnsupported
from devkit_adaptive.features.boundary.models.record import TASK_PATTERN, BoundaryRecord
from devkit_adaptive.features.boundary.repositories.records import Invalid, Records
from devkit_adaptive.features.boundary.services.scope import task_id


def repository(root: Path) -> Path:
    found = git_toplevel(root)
    if found is None:
        raise RepositoryUnsupported(f"workspace root is not a Git worktree: {root}")
    return found.resolve()


def timestamp() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")


def invalid_notice(invalid: Invalid, level: Level = Level.WARNING) -> BoundaryRecordInvalid:
    """``ADAPTIVE_BOUNDARY_RECORD_INVALID`` naming the unparseable record's task: a warning by default, an exit ``1``
    error at ``Level.ERROR`` (the command needed that very record)."""
    return BoundaryRecordInvalid(
        f"boundary record of task {invalid.task} cannot be parsed: {invalid.reason}",
        level=level,
        exit_code=ExitCode.FINDINGS if level is Level.ERROR else None,
        target_files=[str(invalid.path)],
        fix=_invalid_fix(invalid),
    )


def _invalid_fix(invalid: Invalid) -> str:
    """Clear a task's own record; a file whose name is no task ID cannot be cleared by task, so remove the file."""
    again = f"record the task again with {devkit_command('adaptive boundary snapshot')} if it is still delegated"
    if not TASK_PATTERN.fullmatch(invalid.task):
        return f"Remove the file {invalid.path}: its name is not a task ID; then {again}"
    return f"Remove the record with {devkit_command(f'adaptive boundary clear --task {invalid.task}')}, then {again}"


def require_record(records: Records, task: str) -> BoundaryRecord:
    """The record of ``task``: ``ADAPTIVE_BOUNDARY_UNKNOWN`` when none, and ``ADAPTIVE_BOUNDARY_RECORD_INVALID``
    raised as an exit ``1`` error when the task's own record cannot be parsed."""
    task_id(task)
    try:
        return records.read(task)
    except FileNotFoundError:
        raise BoundaryUnknown(f"no boundary record for task {task}") from None
    except Invalid as exc:
        raise invalid_notice(exc, Level.ERROR) from exc
