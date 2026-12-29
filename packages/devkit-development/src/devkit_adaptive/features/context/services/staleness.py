"""Decide whether a record's ``Source`` still covers the work on HEAD."""

from __future__ import annotations

from pathlib import Path

from devkit_core.core import is_ancestor

from devkit_adaptive.features.context.models.record import Staleness
from devkit_adaptive.features.context.repositories.git import commits_changing_others
from devkit_adaptive.utils.git import optional_revision

LISTED = 20


def _listed(entries: list[tuple[str, str]]) -> tuple[str, ...]:
    lines = [f"{identifier[:12]} {subject}".rstrip() for identifier, subject in entries[:LISTED]]
    if len(entries) > LISTED:
        lines.append(f"and {len(entries) - LISTED} older commit(s)")
    return tuple(lines)


def commit_to_record(root: Path, record: str) -> str | None:
    """The newest commit reachable from HEAD that changes a path other than the worktree-relative ``record`` (HEAD
    itself when there is none); ``None`` when HEAD has no commit yet."""
    head = optional_revision(root, "HEAD")
    if head is None:
        return None
    newest = commits_changing_others(root, None, head, record)[:1]
    return newest[0][0] if newest else head


def staleness(root: Path, source: str, record: str) -> Staleness:
    """Stale when ``source`` names no commit, is not an ancestor of HEAD, or a commit in ``source..HEAD`` changes a
    path other than the worktree-relative ``record``. The commit to record is the newest commit reachable from HEAD
    that changes a path other than the record (HEAD itself when there is none)."""
    head = optional_revision(root, "HEAD")
    if head is None:
        return Staleness(True, "HEAD has no commit yet")
    resolved = optional_revision(root, source)
    if resolved is None or not is_ancestor(root, resolved, head):
        reason = (
            f"Source {source} names no commit"
            if resolved is None
            else f"Source {source} is not an ancestor of HEAD {head[:12]}"
        )
        return Staleness(True, reason, commit_to_record(root, record))
    entries = commits_changing_others(root, resolved, head, record)
    if not entries:
        return Staleness(False)
    return Staleness(
        True,
        f"{len(entries)} commit(s) after Source {source} changed paths other than {record}",
        entries[0][0],
        _listed(entries),
    )
