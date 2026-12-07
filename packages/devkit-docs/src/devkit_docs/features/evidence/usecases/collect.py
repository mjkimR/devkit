"""The collected evidence index of a workspace: one ``pytest --collect-only`` run (``ADR-collected-rule-evidence``),
then, in declaration order, every declared evidence source the selection's capabilities route to
(``ADR-external-evidence-sources``, ``ADR-scoped-evidence-sources``), merged.

This is the library entry later lookups and reports reuse instead of reading markers themselves. The sources are read
before anything runs, so a malformed entry costs no collection. A source that cannot run on this host (exit ``69`` or
its bare command not on ``PATH``) is listed as unavailable and the collection continues without it
(``ADR-unavailable-evidence-source``); a key a source writes that is invalid, unresolved or outside its scope is
dropped and listed with the index's invalid links (``ADR-warning-source-keys``); the first broken step stops the
collection (``ADR-evidence-source-failure``).
"""

from __future__ import annotations

import json
import sys
from collections.abc import Callable, Collection
from pathlib import Path

from devkit_core.base.usecase import BaseUseCase

from devkit_docs.features.documents import DocumentIndex
from devkit_docs.features.documents.repositories.config import read_docs_config
from devkit_docs.features.evidence.models.errors import (
    EvidenceCollectionFailedError,
    EvidenceCollectionUnavailableError,
    EvidencePluginDisabledError,
    EvidenceSourceFailedError,
    EvidenceSourceUnavailableWarning,
)
from devkit_docs.features.evidence.models.evidence import EvidenceIndex, InvalidLink, UnavailableSource
from devkit_docs.features.evidence.models.source import EvidenceSource
from devkit_docs.features.evidence.repositories.collection import (
    INDEX_OPTION,
    CollectionRun,
    pytest_importable,
    run_collection,
)
from devkit_docs.features.evidence.repositories.sources import INDEX_VARIABLE, SourceRun, run_source
from devkit_docs.features.evidence.services.sources import (
    SourceTests,
    merge,
    parse_sources,
    source_keys,
    source_tests,
)

# pytest's exit codes: tests collected, no tests collected, usage error.
OK, NO_TESTS, USAGE_ERROR = 0, 5, 4
# The exit code by which a source says it cannot run on this host (EX_UNAVAILABLE of sysexits.h).
UNAVAILABLE = 69
# How many trailing lines of the collection output a failure carries.
OUTPUT_LINES = 40


def _run_source(root: Path, source: EvidenceSource) -> SourceRun:
    return run_source(root, source)


def _tail(output: str) -> str:
    lines = output.rstrip().splitlines()
    shown = lines[-OUTPUT_LINES:]
    omitted = f"... ({len(lines) - len(shown)} earlier lines omitted)\n" if len(lines) > len(shown) else ""
    return omitted + "\n".join(shown)


def _plugin_disabled(run: CollectionRun) -> bool:
    """pytest refused ``--contract-index`` as an unknown option: the project turned the plugin off."""
    return run.returncode == USAGE_ERROR and "unrecognized arguments" in run.output and INDEX_OPTION in run.output


def _source_failure(source: EvidenceSource, message: str) -> EvidenceSourceFailedError:
    if source.setup:
        return EvidenceSourceFailedError(f"source {source.name}: {message}", fix=source.setup)
    return EvidenceSourceFailedError(f"source {source.name}: {message}")


def _unavailable(source: EvidenceSource, message: str) -> UnavailableSource:
    scope = ", ".join(source.capabilities) if source.capabilities is not None else "every capability"
    text = f"source {source.name} is unavailable on this host (capabilities: {scope}); its tests were not collected: "
    text += message
    notice = (
        EvidenceSourceUnavailableWarning(text, fix=source.setup)
        if source.setup
        else EvidenceSourceUnavailableWarning(text)
    )
    return UnavailableSource(source.name, source.capabilities, notice)


class CollectEvidenceUseCase(BaseUseCase):
    """CollectEvidence execution boundary: run the collection of ``root`` with the interpreter running devkit, then
    every declared evidence source that has no ``capabilities`` or whose ``capabilities`` hold one of
    ``capabilities`` (every source when ``capabilities`` is ``None``), and return the merged index with its
    unavailable sources. ``DOCS_CONFIG_INVALID`` for a malformed source entry before anything runs;
    ``EVIDENCE_COLLECTION_UNAVAILABLE`` when that interpreter has no pytest, ``EVIDENCE_PLUGIN_DISABLED`` when the
    project turned the plugin off (it is never re-enabled here), ``EVIDENCE_COLLECTION_FAILED`` for any exit other than
    ``0`` or ``5`` or an unreadable index, and ``EVIDENCE_SOURCE_FAILED`` for the first source that is broken: it
    cannot start while not unavailable, exits other than ``0`` and ``69``, or writes no valid index. ``index`` is the
    project's document index when the caller has it loaded."""

    def __init__(
        self,
        run: Callable[[Path, str], CollectionRun] | None = None,
        importable: Callable[[], bool] | None = None,
        python: str | None = None,
        run_source: Callable[[Path, EvidenceSource], SourceRun] | None = None,
    ) -> None:
        self._run = run or run_collection
        self._importable = importable or pytest_importable
        self._python = python or sys.executable
        self._run_source = run_source or _run_source

    def execute(
        self, root: Path, index: DocumentIndex | None = None, capabilities: Collection[str] | None = None
    ) -> EvidenceIndex:
        loaded: list[DocumentIndex] = [index] if index is not None else []

        def documents() -> DocumentIndex:
            if not loaded:
                loaded.append(DocumentIndex.load(root))
            return loaded[0]

        declared = parse_sources(root, read_docs_config(root).evidence_sources, documents)
        pytest = self._pytest(root)
        sources = [source for source in declared if source.runs_for(capabilities)]
        if not sources:
            return pytest
        unavailable: list[UnavailableSource] = []
        contributions: list[SourceTests] = []
        for source in sources:
            outcome = self._source(root, documents, source)
            if isinstance(outcome, UnavailableSource):
                unavailable.append(outcome)
            else:
                contributions.append(outcome)
        merged = merge(pytest, contributions)
        return EvidenceIndex(merged.collected, merged.rules, merged.invalid, tuple(unavailable))

    def _source(
        self, root: Path, documents: Callable[[], DocumentIndex], source: EvidenceSource
    ) -> SourceTests | UnavailableSource:
        run = self._run_source(root, source)
        if run.missing:
            return _unavailable(source, run.error or f"{source.command[0]} is not found on PATH")
        if run.error is not None:
            raise _source_failure(source, f"could not start {' '.join(source.command)}: {run.error}")
        if run.returncode == UNAVAILABLE:
            return _unavailable(source, f"exited {UNAVAILABLE}:\n{_tail(run.output)}")
        if run.returncode != OK:
            raise _source_failure(source, f"exited {run.returncode}:\n{_tail(run.output)}")
        if run.index is None:
            raise _source_failure(source, f"wrote no contract index to {INDEX_VARIABLE}:\n{_tail(run.output)}")
        try:
            written = EvidenceIndex.from_dict(json.loads(run.index))
        except ValueError as exc:
            raise _source_failure(source, f"the contract index is malformed: {exc}\n{_tail(run.output)}") from exc
        canonical, dropped = source_keys(documents(), source, written.rules)
        dropped += [
            InvalidLink(item.node, item.argument, item.code, item.message, source.name) for item in written.invalid
        ]
        return written.collected, source_tests(source.name, written, canonical), dropped

    def _pytest(self, root: Path) -> EvidenceIndex:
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
