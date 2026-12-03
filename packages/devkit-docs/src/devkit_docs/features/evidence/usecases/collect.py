"""The collected evidence index of a workspace, from one ``pytest --collect-only`` run (``ADR-collected-rule-evidence``).

This is the library entry later lookups and reports reuse instead of reading markers themselves.
"""

from __future__ import annotations

import json
import sys
from collections.abc import Callable
from pathlib import Path

from devkit_core.base.usecase import BaseUseCase

from devkit_docs.features.evidence.models.errors import (
    EvidenceCollectionFailedError,
    EvidenceCollectionUnavailableError,
    EvidencePluginDisabledError,
)
from devkit_docs.features.evidence.models.evidence import EvidenceIndex
from devkit_docs.features.evidence.repositories.collection import (
    INDEX_OPTION,
    CollectionRun,
    pytest_importable,
    run_collection,
)

# pytest's exit codes: tests collected, no tests collected, usage error.
OK, NO_TESTS, USAGE_ERROR = 0, 5, 4
# How many trailing lines of the collection output a failure carries.
OUTPUT_LINES = 40


def _tail(output: str) -> str:
    lines = output.rstrip().splitlines()
    shown = lines[-OUTPUT_LINES:]
    omitted = f"... ({len(lines) - len(shown)} earlier lines omitted)\n" if len(lines) > len(shown) else ""
    return omitted + "\n".join(shown)


def _plugin_disabled(run: CollectionRun) -> bool:
    """pytest refused ``--contract-index`` as an unknown option: the project turned the plugin off."""
    return run.returncode == USAGE_ERROR and "unrecognized arguments" in run.output and INDEX_OPTION in run.output


class CollectEvidenceUseCase(BaseUseCase):
    """CollectEvidence execution boundary: run the collection of ``root`` with the interpreter running devkit and
    return its index. ``EVIDENCE_COLLECTION_UNAVAILABLE`` when that interpreter has no pytest,
    ``EVIDENCE_PLUGIN_DISABLED`` when the project turned the plugin off (it is never re-enabled here) and
    ``EVIDENCE_COLLECTION_FAILED`` for any exit other than ``0`` or ``5`` or an unreadable index."""

    def __init__(
        self,
        run: Callable[[Path, str], CollectionRun] | None = None,
        importable: Callable[[], bool] | None = None,
        python: str | None = None,
    ) -> None:
        self._run = run or run_collection
        self._importable = importable or pytest_importable
        self._python = python or sys.executable

    def execute(self, root: Path) -> EvidenceIndex:
        if not self._importable():
            raise EvidenceCollectionUnavailableError(f"pytest cannot be imported by {self._python}")
        run = self._run(root, self._python)
        if _plugin_disabled(run):
            raise EvidencePluginDisabledError(
                f"the project's pytest configuration turns the contract plugin off, so {INDEX_OPTION} is unknown"
            )
        if run.returncode not in (OK, NO_TESTS):
            raise EvidenceCollectionFailedError(f"pytest --collect-only exited {run.returncode}:\n{_tail(run.output)}")
        if run.index is None:
            raise EvidenceCollectionFailedError(f"pytest --collect-only wrote no contract index:\n{_tail(run.output)}")
        try:
            return EvidenceIndex.from_dict(json.loads(run.index))
        except ValueError as exc:
            raise EvidenceCollectionFailedError(f"the contract index is malformed: {exc}") from exc
