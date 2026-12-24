"""Compare a task worktree with its recorded boundary: changed paths and audit findings."""

from collections.abc import Iterable
from dataclasses import replace
from pathlib import Path

from devkit_core.base.errors import GitError
from devkit_core.core import is_ancestor

from devkit_adaptive.features.boundary.models.record import (
    COMMIT_NOT_GRANTED,
    DIRTY_AT_ASSIGN_CHANGED,
    HEAD_NOT_DESCENDANT,
    HUB_ONLY,
    OUTSIDE_SCOPE,
    BoundaryRecord,
    Finding,
    TaskChanges,
)
from devkit_adaptive.features.boundary.repositories import git
from devkit_adaptive.features.boundary.services.scope import covered


def dirty_at_assign(tree: Path, paths: list[str]) -> dict[str, str | None]:
    return {path: git.digest(tree, path) for path in paths}


def changes(tree: Path, record: BoundaryRecord) -> TaskChanges:
    """The changes of the present worktree ``tree`` since ``record``; a recorded HEAD Git no longer knows counts as
    not an ancestor."""
    current = git.head(tree)
    try:
        descendant = is_ancestor(tree, record.head, current)
    except GitError:
        descendant = False
    committed = git.committed(tree, record.head, current) if descendant else []
    commits = git.count(tree, record.head, current) if descendant else 0
    changed_dirty = sorted(path for path, value in record.dirty_at_assign.items() if git.digest(tree, path) != value)
    unchanged = set(record.dirty_at_assign).difference(changed_dirty)
    # A changed dirty-at-assignment path is a change even when it is clean now (an edit reverted, a file removed).
    uncommitted = sorted({path for path in git.dirty(tree) if path not in unchanged} | set(changed_dirty))
    return TaskChanges(
        record=record,
        head=current,
        descendant=descendant,
        commits=commits,
        committed=tuple(committed),
        uncommitted=tuple(uncommitted),
        dirty_at_assign_changed=tuple(changed_dirty),
    )


def without_others(found: TaskChanges, siblings: Iterable[TaskChanges]) -> TaskChanges:
    """``found`` without the paths another task of the same worktree accounts for (``_accounts_for``) and that the
    scope of ``found`` does not cover, listed by task in ``others``. Git cannot tell who wrote a path."""
    others = []
    for sibling in siblings:
        paths = tuple(
            path
            for path in found.changed
            if not covered(found.record.scope, path) and _accounts_for(sibling, found, path)
        )
        if paths:
            others.append((sibling.record.task, paths))
    left_out = {path for _, paths in others for path in paths}

    def kept(paths: tuple[str, ...]) -> tuple[str, ...]:
        return tuple(path for path in paths if path not in left_out)

    return replace(
        found,
        committed=kept(found.committed),
        uncommitted=kept(found.uncommitted),
        dirty_at_assign_changed=kept(found.dirty_at_assign_changed),
        others=tuple(others),
    )


def _accounts_for(sibling: TaskChanges, found: TaskChanges, path: str) -> bool:
    """Whether ``path`` lies in the sibling's scope and changed since the sibling's own snapshot: it differs from that
    snapshot now, or the earlier recorded sibling had changed it when ``found`` was recorded and has undone it since.
    A path changed before the sibling was recorded stays with ``found``."""
    if not covered(sibling.record.scope, path):
        return False
    if path in sibling.changed:
        return True
    return path in found.dirty_at_assign_changed and sibling.record.recorded_at <= found.record.recorded_at


def findings(found: TaskChanges, hub_only: tuple[str, ...]) -> list[Finding]:
    """The audit findings of ``found``, head and commit findings first, then each changed path in order."""
    record = found.record
    result: list[Finding] = []
    if not found.descendant:
        result.append(Finding(HEAD_NOT_DESCENDANT, commit=found.head))
    elif found.commits and not record.commit:
        result.append(Finding(COMMIT_NOT_GRANTED, commit=found.head))
    changed_dirty = set(found.dirty_at_assign_changed)
    for path in found.changed:
        if not covered(record.scope, path):
            result.append(Finding(OUTSIDE_SCOPE, path=path))
        if covered(hub_only, path):
            result.append(Finding(HUB_ONLY, path=path))
        if path in changed_dirty:
            result.append(Finding(DIRTY_AT_ASSIGN_CHANGED, path=path))
    return result
