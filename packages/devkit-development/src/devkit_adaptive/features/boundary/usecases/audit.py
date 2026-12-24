"""Audit a returned task against its recorded boundary (``devkit adaptive boundary audit``)."""

from pathlib import Path

from devkit.advisory import AdvisoryError
from devkit_core.base.usecase import BaseUseCase

from devkit_adaptive.base.errors import BoundaryViolation, ExtensionsRefused
from devkit_adaptive.features.boundary.models.record import Result
from devkit_adaptive.features.boundary.services.audit import findings
from devkit_adaptive.features.boundary.usecases.changes import TaskChangesUseCase
from devkit_adaptive.features.extensions.usecases.resolve import ResolveExtensionsUseCase


class AuditBoundaryUseCase(BaseUseCase):
    """``execute(root, task) -> Result``: every finding of the task's worktree against its record, as one
    ``ADAPTIVE_BOUNDARY_VIOLATION`` error with a detail line per finding. ``hub_only`` prefixes come from the
    resolved extensions of the project at ``root``; when the extensions are refused, their findings are errors too
    and the hub-only check is skipped. ``other_tasks`` lists the changed paths left to other recorded tasks of the same
    worktree. Raises as ``TaskChangesUseCase`` does."""

    def execute(self, root: Path, task: str) -> Result:
        found = TaskChangesUseCase().execute(root, task)
        errors: list[AdvisoryError] = []
        hub_only: tuple[str, ...] = ()
        try:
            hub_only = ResolveExtensionsUseCase().execute(root).hub_only
        except ExtensionsRefused as refused:
            errors.extend(refused.findings)
        items = findings(found, hub_only)
        if items:
            errors.insert(
                0,
                BoundaryViolation(
                    f"task {task} changed what its boundary does not grant: {len(items)} finding(s)",
                    *(f"{item.subject()} ({item.kind})" for item in items),
                ),
            )
        record = found.record
        return Result(
            {
                "task": task,
                "worktree": record.worktree,
                "base": record.head,
                "head": found.head,
                "descendant": found.descendant,
                "commits": found.commits,
                "changed_paths": {"committed": list(found.committed), "uncommitted": list(found.uncommitted)},
                "other_tasks": [{"task": other, "paths": list(paths)} for other, paths in found.others],
                "findings": [item.to_dict() for item in items],
            },
            list(found.notices),
            errors,
        )
