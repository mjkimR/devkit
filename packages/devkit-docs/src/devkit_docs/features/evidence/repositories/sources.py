"""The run of an evidence source: its command without a shell, its captured output and the index file it wrote.

Each run gets a fresh ``DEVKIT_CONTRACT_INDEX`` in a temporary directory outside the workspace, removed before
``run_source`` returns whatever happened, and ``DEVKIT_WORKSPACE_ROOT`` (``CAP-DOCS-contract-evidence`` section 3.7). A
command whose first element is a bare name (no ``/``) that names no executable on ``PATH`` is not started and is
reported ``missing`` (``ADR-unavailable-evidence-source``).
"""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

from devkit_docs.features.evidence.models.source import EvidenceSource

INDEX_VARIABLE = "DEVKIT_CONTRACT_INDEX"
ROOT_VARIABLE = "DEVKIT_WORKSPACE_ROOT"
INDEX_FILE = "contract-index.json"


@dataclass(frozen=True)
class SourceRun:
    """The outcome of one source run: ``error`` when the command could not start (``returncode`` is then ``None``),
    ``missing`` as well when its bare command name is not on ``PATH``, its combined output and the index text it wrote
    (``None`` when it wrote none)."""

    returncode: int | None
    output: str
    index: str | None
    error: str | None = None
    missing: bool = False


def run_source(root: Path, source: EvidenceSource) -> SourceRun:
    """Run ``source`` for the workspace ``root`` and read the index it wrote."""
    program = source.command[0]
    if "/" not in program and shutil.which(program) is None:
        return SourceRun(None, "", None, f"{program} is not found on PATH", missing=True)
    with tempfile.TemporaryDirectory(prefix="devkit-evidence-source-") as directory:
        index = Path(directory) / INDEX_FILE
        environment = {**os.environ, INDEX_VARIABLE: str(index), ROOT_VARIABLE: str(root.resolve())}
        try:
            completed = subprocess.run(
                list(source.command),
                cwd=root / source.cwd if source.cwd else root,
                env=environment,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
            )
        except OSError as exc:
            return SourceRun(None, "", None, str(exc))
        text = index.read_text(encoding="utf-8", errors="replace") if index.is_file() else None
    return SourceRun(completed.returncode, completed.stdout + completed.stderr, text)
