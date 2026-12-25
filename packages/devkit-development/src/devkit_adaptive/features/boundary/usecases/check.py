"""Report the recorded task scopes that overlap within one worktree (``devkit adaptive boundary check``)."""

from itertools import combinations
from pathlib import Path

from devkit_core.base.usecase import BaseUseCase

from devkit_adaptive.base.errors import ScopeOverlap
from devkit_adaptive.features.boundary.models.record import Result
from devkit_adaptive.features.boundary.repositories.records import Records
from devkit_adaptive.features.boundary.services.scope import overlapping
from devkit_adaptive.features.boundary.usecases.workspace import invalid_notice
from devkit_adaptive.features.extensions.repositories.worktree import repository


class CheckBoundariesUseCase(BaseUseCase):
    """``execute(root) -> Result``: one ``ADAPTIVE_SCOPE_OVERLAP`` finding per overlapping pair of tasks recorded in
    the same worktree; each unparseable record is an ``ADAPTIVE_BOUNDARY_RECORD_INVALID`` notice and is skipped."""

    def execute(self, root: Path) -> Result:
        records, invalid = Records(repository(root)).read_all()
        overlaps = []
        errors = []
        for first, second in combinations(records, 2):
            pairs = overlapping(first.scope, second.scope) if first.worktree == second.worktree else []
            if pairs:
                overlaps.append(
                    {
                        "tasks": [first.task, second.task],
                        "pairs": [{first.task: mine, second.task: theirs} for mine, theirs in pairs],
                    }
                )
                errors.append(
                    ScopeOverlap(
                        f"tasks {first.task} and {second.task} hold overlapping scopes",
                        *(f"{first.task}: {mine}; {second.task}: {theirs}" for mine, theirs in pairs),
                    )
                )
        return Result(
            {"tasks": [record.task for record in records], "overlaps": overlaps},
            [invalid_notice(item) for item in invalid],
            errors,
        )
