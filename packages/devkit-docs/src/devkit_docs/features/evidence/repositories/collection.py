"""The I/O of contract evidence: the ``pytest --collect-only`` run, the index file and the workspace head.

``run_collection`` runs ``<python> -m pytest --collect-only -q --contract-index <file>`` from the workspace root under
the project's own pytest configuration, with the index file in a temporary directory outside the workspace that is
removed before it returns, whatever happened (``CAP-DOCS-contract-evidence``).
"""

from __future__ import annotations

import importlib.util
import json
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

from devkit_core.base.errors import GitError
from devkit_core.core.git import run_git

from devkit_docs.features.evidence.models.evidence import EvidenceIndex

INDEX_OPTION = "--contract-index"
INDEX_FILE = "contract-index.json"


@dataclass(frozen=True)
class CollectionRun:
    """The outcome of one collection run: pytest's exit code, its combined output and the index text it wrote
    (``None`` when it wrote none)."""

    returncode: int
    output: str
    index: str | None


def pytest_importable() -> bool:
    """Whether the interpreter running devkit can import pytest."""
    return importlib.util.find_spec("pytest") is not None


def collection_command(python: str, index: Path) -> list[str]:
    return [python, "-m", "pytest", "--collect-only", "-q", f"{INDEX_OPTION}={index}"]


def run_collection(root: Path, python: str) -> CollectionRun:
    """Run the collection of the workspace ``root`` with ``python`` and read the index it wrote."""
    with tempfile.TemporaryDirectory(prefix="devkit-evidence-") as directory:
        index = Path(directory) / INDEX_FILE
        completed = subprocess.run(
            collection_command(python, index),
            cwd=root,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
        text = index.read_text(encoding="utf-8") if index.is_file() else None
    return CollectionRun(completed.returncode, completed.stdout + completed.stderr, text)


def write_index(path: Path, index: EvidenceIndex) -> None:
    """Write ``index`` as one JSON object to ``path``."""
    path.write_text(json.dumps(index.to_dict(), separators=(",", ":")) + "\n", encoding="utf-8")


def git_head(root: Path) -> str | None:
    """The commit ``HEAD`` names in the Git work tree of ``root``; ``None`` outside Git or before the first commit."""
    try:
        return run_git(root, "rev-parse", "--verify", "--quiet", "HEAD").decode().strip() or None
    except GitError:
        return None
