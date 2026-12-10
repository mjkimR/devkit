"""Scope rules: task IDs, scope normalization, coverage and overlap of literal prefixes (CAP-DLV-adaptive-kernel
``literal-scope``) and patterns (``glob-scope``)."""

import posixpath
from collections.abc import Iterable, Sequence
from pathlib import Path

from devkit_core.base.errors import ArgumentError
from devkit_docs.utils.paths import covers

from devkit_adaptive.features.boundary.models.record import TASK_PATTERN
from devkit_adaptive.utils import patterns


def task_id(value: str) -> str:
    if not TASK_PATTERN.fullmatch(value):
        raise ArgumentError(
            f"task ID {value!r} must match ^[a-z0-9][a-z0-9-]{{0,39}}$",
            target_files=["--task"],
            fix="Pass a task ID of lowercase letters, digits and hyphens, starting with a letter or digit",
        )
    return value


def normalize(root: Path, values: Sequence[str]) -> list[str]:
    """``values`` as normalized entries relative to the worktree ``root``, in order and without duplicates.

    A literal entry becomes a prefix: ``.`` covers the worktree, ``.`` and ``..`` collapse lexically and symbolic
    links are not followed; an empty entry or a path outside the worktree is ``ArgumentError``. An entry with a glob
    character is a pattern kept as written without a trailing ``/``; an invalid pattern is ``ArgumentError``."""
    fix = "Pass literal paths or patterns relative to the worktree root; . covers the whole worktree"
    if not values:
        raise ArgumentError("--scope needs at least one path", target_files=["--scope"], fix=fix)
    result: list[str] = []
    for value in values:
        entry = _pattern(value, fix) if patterns.is_pattern(value) else _literal(root, value, fix)
        if entry not in result:
            result.append(entry)
    return result


def _pattern(value: str, fix: str) -> str:
    try:
        return patterns.validate(value)
    except ValueError as exc:
        raise ArgumentError(f"scope pattern {value!r} is invalid: {exc}", fix=fix) from None


def _literal(root: Path, value: str, fix: str) -> str:
    if not value.strip():
        raise ArgumentError(f"scope must be a literal path inside the worktree: {value!r}", fix=fix)
    # Lexical: ``.`` and ``..`` collapse but no link is followed, so the entry stays the literal prefix.
    path = Path(posixpath.normpath((root / value).as_posix()))
    base = _worktree_alias(root, path)
    if base is None:
        raise ArgumentError(f"scope must be a literal path inside the worktree: {value!r}", fix=fix)
    return path.relative_to(base).as_posix()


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
    """Whether an entry of ``scope`` covers ``path``: a literal prefix on whole segments (``src/a`` covers ``src/a/b``,
    not ``src/ab``), a pattern when it matches ``path`` or one of its ancestor directories."""
    return any(patterns.covers(entry, path) if patterns.is_pattern(entry) else covers(entry, path) for entry in scope)


def overlapping(first: Iterable[str], second: Iterable[str]) -> list[tuple[str, str]]:
    """Each pair of entries, one from each scope, that cover a common path: for two literal prefixes, one covers the
    other."""
    others = list(second)
    return [(mine, theirs) for mine in first for theirs in others if _overlap(mine, theirs)]


def _overlap(first: str, second: str) -> bool:
    if patterns.is_pattern(first) or patterns.is_pattern(second):
        return patterns.intersects(first, second)
    return covers(first, second) or covers(second, first)
