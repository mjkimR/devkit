"""Read the Git facts ``context check`` needs: the worktree, commits and the history after ``Source``.

Every command reads only: no index refresh, no write under the worktree or the Git directory.
"""

from __future__ import annotations

import re
from pathlib import Path

from devkit_core.core.git import run_git_result
from devkit_dist.features.project.repositories.project import git_toplevel

from devkit_adaptive.base.errors import RepositoryUnsupported

_COMMIT = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})")


def repository(root: Path) -> Path:
    """The top level of the Git worktree containing ``root``; ``RepositoryUnsupported`` outside Git."""
    found = git_toplevel(root)
    if found is None:
        raise RepositoryUnsupported(f"workspace root is not a Git worktree: {root}")
    return found.resolve()


def commit(root: Path, value: str) -> str | None:
    """The full commit ID ``value`` names, or ``None`` when it names no commit."""
    result = run_git_result(
        root, "rev-parse", "--verify", "--quiet", "--end-of-options", value + "^{commit}", ok_returncodes=(0, 1, 128)
    )
    found = result.stdout.decode("utf-8", "replace").strip()
    # A leading ``^`` makes rev-parse print ``^<id>``: only a bare full ID is a commit.
    return found if not result.returncode and _COMMIT.fullmatch(found) else None


def is_ancestor(root: Path, ancestor: str, descendant: str) -> bool:
    result = run_git_result(root, "merge-base", "--is-ancestor", ancestor, descendant, ok_returncodes=(0, 1))
    return result.returncode == 0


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
