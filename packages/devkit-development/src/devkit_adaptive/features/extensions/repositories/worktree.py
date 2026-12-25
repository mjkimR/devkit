"""The Git work tree every adaptive feature works in.

It stands in ``extensions``, the one feature that ``boundary``, ``context`` and ``plan`` may all import.
"""

from pathlib import Path

from devkit_dist.features.project.repositories.project import git_toplevel

from devkit_adaptive.base.errors import RepositoryUnsupported


def repository(root: Path) -> Path:
    """The top level of the Git work tree containing ``root``; ``ADAPTIVE_REPOSITORY_UNSUPPORTED`` outside Git."""
    found = git_toplevel(root)
    if found is None:
        raise RepositoryUnsupported(f"workspace root is not a Git worktree: {root}")
    return found.resolve()
