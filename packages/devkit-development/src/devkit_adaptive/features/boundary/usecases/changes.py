"""Public read use case: a recorded task's base, worktree and changed paths.

``plan --task`` and ``boundary audit`` read a task's changes through ``TaskChangesUseCase`` only.
"""

from dataclasses import replace
from pathlib import Path

from devkit_core.base.usecase import BaseUseCase

from devkit_adaptive.features.boundary.models.record import TaskChanges
from devkit_adaptive.features.boundary.repositories import git
from devkit_adaptive.features.boundary.repositories.records import Records
from devkit_adaptive.features.boundary.services.audit import changes, without_others
from devkit_adaptive.features.boundary.usecases.workspace import invalid_notice, require_record
from devkit_adaptive.features.extensions.repositories.worktree import repository


class TaskChangesUseCase(BaseUseCase):
    """``execute(root, task) -> TaskChanges``: the record of ``task`` (``record.head`` is the base,
    ``record.worktree`` the task worktree) and what that worktree changed since: ``committed`` paths of
    ``record.head..HEAD`` (none when HEAD does not descend from it, see ``descendant``), ``uncommitted`` paths (both
    names of a rename, untracked included, an unchanged dirty-at-assignment path excluded) and ``changed``, both
    sorted. A path that another recorded task of the same worktree changed inside its own scope is left out of these
    and listed under that task in ``others``, unless the scope of ``task`` covers it too. ``notices`` holds an
    ``ADAPTIVE_BOUNDARY_RECORD_INVALID`` warning for each other unparseable record, which the caller reports before
    continuing.

    Raises ``ArgumentError`` for a malformed task ID, ``ADAPTIVE_BOUNDARY_UNKNOWN`` (exit ``1``) without a record,
    ``ADAPTIVE_BOUNDARY_RECORD_INVALID`` (exit ``1``) when the task's record cannot be parsed,
    ``ADAPTIVE_REPOSITORY_UNSUPPORTED`` outside Git and ``ADAPTIVE_WORKTREE_UNAVAILABLE`` when the recorded
    worktree is gone. Reads only; writes nothing.
    """

    def execute(self, root: Path, task: str) -> TaskChanges:
        repo = repository(root)
        records = Records(repo)
        record = require_record(records, task)
        tree = git.require_worktree(repo, Path(record.worktree))
        recorded, invalid = records.read_all()
        siblings = [
            changes(tree, other) for other in recorded if other.task != task and other.worktree == record.worktree
        ]
        notices = tuple(invalid_notice(item) for item in invalid if item.task != task)
        return replace(without_others(changes(tree, record), siblings), notices=notices)
