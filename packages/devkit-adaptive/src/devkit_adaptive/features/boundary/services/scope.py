"""Literal scope rules: task IDs, scope normalization and whole-segment overlap (CAP-DLV-adaptive-kernel
``literal-scope``)."""

import posixpath
from collections.abc import Iterable, Sequence
from pathlib import Path

from devkit_core.base.errors import ArgumentError
from devkit_docs.utils.paths import covers

from devkit_adaptive.features.boundary.models.record import TASK_PATTERN

GLOB_CHARACTERS = "*?["


def task_id(value: str) -> str:
    if not TASK_PATTERN.fullmatch(value):
        raise ArgumentError(
            f"task ID {value!r} must match ^[a-z0-9][a-z0-9-]{{0,39}}$",
            target_files=["--task"],
            fix="Pass a task ID of lowercase letters, digits and hyphens, starting with a letter or digit",
        )
    return value


def normalize(root: Path, values: Sequence[str]) -> list[str]:
    """``values`` as normalized prefixes relative to the worktree ``root``, in order and without duplicates; ``.``
    covers the worktree. ``.`` and ``..`` collapse lexically and symbolic links are not followed. A glob character, an
    empty entry or a path outside the worktree is ``ArgumentError``."""
    fix = "Pass literal paths relative to the worktree root, without *, ? or [; . covers the whole worktree"
    if not values:
        raise ArgumentError("--scope needs at least one path", target_files=["--scope"], fix=fix)
    result: list[str] = []
    for value in values:
        if not value.strip() or any(char in value for char in GLOB_CHARACTERS):
            raise ArgumentError(f"scope must be a literal path inside the worktree: {value!r}", fix=fix)
        # Lexical: ``.`` and ``..`` collapse but no link is followed, so the entry stays the literal prefix.
        path = Path(posixpath.normpath((root / value).as_posix()))
        base = _worktree_alias(root, path)
        if base is None:
            raise ArgumentError(f"scope must be a literal path inside the worktree: {value!r}", fix=fix)
        entry = path.relative_to(base).as_posix()
        if entry not in result:
            result.append(entry)
    return result


def _worktree_alias(root: Path, path: Path) -> Path | None:
    """The ancestor of ``path`` (itself included) that is ``root``, or that resolves to ``root`` when an absolute value
    names the worktree through a symbolic link alias; only that root part is resolved, never the entry below it."""
    if path.is_relative_to(root):
        return root
    for ancestor in (path, *path.parents):
        if ancestor.exists() and ancestor.resolve() == root:
            return ancestor
    return None


def covered(scope: Iterable[str], path: str) -> bool:
    """Whether a prefix of ``scope`` covers ``path`` on whole segments (``src/a`` covers ``src/a/b``, not
    ``src/ab``)."""
    return any(covers(entry, path) for entry in scope)


def overlapping(first: Iterable[str], second: Iterable[str]) -> list[tuple[str, str]]:
    """Each pair of prefixes, one from each scope, where one covers the other."""
    others = list(second)
    return [(mine, theirs) for mine in first for theirs in others if covers(mine, theirs) or covers(theirs, mine)]
