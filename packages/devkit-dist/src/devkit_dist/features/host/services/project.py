"""The devkit project precondition of host commands; reads only."""

from __future__ import annotations

from pathlib import Path

from devkit_core.base.errors import ArgumentError


def require_project(root: Path) -> None:
    """Raise ``ArgumentError`` (``--workspace-root``) unless ``root`` holds ``.devkit/``; reads only."""
    if not (root / ".devkit").is_dir():
        raise ArgumentError(
            f"{root} is not a devkit project: it holds no .devkit/ directory",
            target_files=["--workspace-root"],
            fix="Run the command inside a devkit project, or pass the project's root to -w/--workspace-root",
        )
