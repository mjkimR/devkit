"""Read the history of changes outside the current-context record.

Every command reads only: no index refresh, no write under the worktree or the Git directory.
"""

from __future__ import annotations

from pathlib import Path

from devkit_core.core.git import run_git_result


def _excluding(record: str) -> tuple[str, ...]:
    return ("--", ":(top)", f":(top,exclude,literal){record}")


def commits_changing_others(root: Path, base: str | None, head: str, record: str) -> list[tuple[str, str]]:
    """``(id, subject)`` of each commit in ``base..head`` (every commit reachable from ``head`` when ``base`` is
    ``None``), newest first, that changes a path other than the worktree-relative ``record``."""
    revisions = f"{base}..{head}" if base is not None else head
    result = run_git_result(
        root, "log", "--format=%H%x09%s", "--end-of-options", revisions, *_excluding(record), ok_returncodes=(0,)
    )
    entries = []
    for line in result.stdout.decode("utf-8", "replace").splitlines():
        identifier, _, subject = line.partition("\t")
        if identifier:
            entries.append((identifier, subject))
    return entries
