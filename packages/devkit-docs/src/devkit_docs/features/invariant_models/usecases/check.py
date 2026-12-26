"""``devkit docs model check``: run a model, compare every result and record a complete passing run
(``CAP-DOCS-invariant-models``)."""

from __future__ import annotations

import os
import time
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from devkit.advisory import AdvisoryError
from devkit_core.base.errors import ArgumentError
from devkit_core.base.usecase import BaseUseCase
from devkit_dist.base.errors import ConfigError
from devkit_dist.base.invocation import AGENT_INVOCATION as DEVKIT

from devkit_docs.features.documents import Document, Kind
from devkit_docs.features.documents.repositories.config import read_docs_config
from devkit_docs.features.invariant_models.models.errors import (
    CHECK_COMMAND,
    ModelCheckerUnavailableError,
    ModelInputChangedError,
    ModelManifestInvalidError,
    ModelResultUnexpectedError,
)
from devkit_docs.features.invariant_models.models.manifest import (
    Manifest,
    ManifestFormatError,
    Run,
    parse_manifest,
)
from devkit_docs.features.invariant_models.models.pin import CheckerPin, checker_pin
from devkit_docs.features.invariant_models.models.record import RunRecord
from devkit_docs.features.invariant_models.models.source import MANIFEST, ModelSource, model_directory
from devkit_docs.features.invariant_models.repositories.checker import (
    checker_path,
    checker_problem,
    find_java,
)
from devkit_docs.features.invariant_models.repositories.files import (
    ModelUnreadableError,
    has_model,
    load_index,
    load_source,
    write_run_record,
)
from devkit_docs.features.invariant_models.repositories.tlc import RunResult, Tlc, outside_workspace, run_all
from devkit_docs.features.invariant_models.services.inputs import changed_inputs, joint_digest, run_inputs
from devkit_docs.features.invariant_models.services.validation import read_manifest

DEFAULT_WORKERS = 5


@dataclass(frozen=True)
class Entry:
    """The result of one manifest entry, ``expected`` and ``actual`` as ``holds``, ``invariant:<name>``,
    ``temporal``, ``error`` or ``timeout``."""

    config: str
    module: str
    expected: str
    actual: str
    seconds: float
    detail: tuple[str, ...]

    @property
    def passed(self) -> bool:
        return self.actual == self.expected

    def to_dict(self) -> dict[str, object]:
        data: dict[str, object] = {
            "config": self.config,
            "module": self.module,
            "expected": self.expected,
            "actual": self.actual,
            "passed": self.passed,
            "seconds": self.seconds,
        }
        return data | ({"detail": list(self.detail)} if self.detail else {})


@dataclass(frozen=True)
class ModelReport:
    """A finished run: ``entries`` in manifest order out of ``total`` in the manifest, ``record`` the path of the run
    record written (``None`` without one) and ``problem`` why the run is no evidence (``None`` when it passed)."""

    document: str
    entries: tuple[Entry, ...]
    total: int
    seconds: float
    record: str | None = None
    problem: AdvisoryError | None = None

    @property
    def unexpected(self) -> tuple[Entry, ...]:
        return tuple(entry for entry in self.entries if not entry.passed)

    def to_dict(self) -> dict[str, object]:
        data: dict[str, object] = {
            "document": self.document,
            "entries": [entry.to_dict() for entry in self.entries],
            "total": self.total,
            "unexpected": len(self.unexpected),
            "record": self.record,
            "seconds": self.seconds,
        }
        return data | ({"error": self.problem.to_dict()} if self.problem is not None else {})


class CheckModelUseCase(BaseUseCase):
    """CheckModel execution boundary.

    Raises an ``AdvisoryError`` when no configuration was started (an unknown ID, argument, manifest, pin or checker);
    a run that finished returns its report, whose ``problem`` is set when it is no evidence.
    """

    def execute(self, root: Path, written: str, *, only: Sequence[str] = (), workers: int | None = None) -> ModelReport:
        if workers is not None and workers < 1:
            raise ArgumentError(
                f"--workers {workers}: must be at least 1", target_files=["--workers"], fix="Pass --workers 1 or more"
            )
        document = _document(root, written)
        source = _source(root, document.path)
        manifest, problems = read_manifest(source)
        if manifest is None or problems:
            raise ModelManifestInvalidError(
                f"the model of {document.id} is invalid: {'; '.join(problems)}",
                target_files=[f"{source.directory}/{MANIFEST}"],
            )
        runs = _selected(manifest, only)
        pin = checker_pin(read_docs_config(root).models)
        java = _available(root, pin)
        if not outside_workspace(root):
            raise ArgumentError(
                "the temporary directory lies inside the workspace, where a model run writes nothing",
                target_files=["TMPDIR"],
                fix="Set TMPDIR to a directory outside the workspace",
            )

        started = time.monotonic()
        results = _run(root, pin, java, source, runs, workers)
        entries = tuple(_entry(result) for result in results)
        inputs = run_inputs(source, manifest, pin)
        changed = _changed(root, document.path, inputs)
        problem = _problem(document.id, entries, changed)
        record = None
        if problem is None and not only:
            record = write_run_record(root, source.directory, RunRecord(document.id, joint_digest(inputs), inputs))
        seconds = round(time.monotonic() - started, 1)
        return ModelReport(document.id, entries, len(manifest.runs), seconds, record, problem)


def _document(root: Path, written: str) -> Document:
    """The invariant document ``written`` names, by ID or alias, when it has a model."""
    index = load_index(root)
    with index.problems_on_refusal():
        document = index.resolve(written)
    fix = f"Pass the ID of an invariant document with a model/ directory ({DEVKIT} docs list invariant)"
    if document.kind is not Kind.INVARIANT:
        raise ArgumentError(f"{written} is no invariant document", target_files=[document.path], fix=fix)
    if not has_model(root, document.path):
        directory = model_directory(document.path)
        raise ArgumentError(f"{document.id} has no model: no directory {directory}/", target_files=[directory], fix=fix)
    return document


def _source(root: Path, path: str) -> ModelSource:
    try:
        return load_source(root, path)
    except ModelUnreadableError as exc:
        raise ModelManifestInvalidError(str(exc), target_files=[model_directory(path)]) from exc


def _selected(manifest: Manifest, only: Sequence[str]) -> list[Run]:
    """The entries to run, in manifest order."""
    known = [run.config for run in manifest.runs]
    unknown = [name for name in dict.fromkeys(only) if name not in known]
    if unknown:
        raise ArgumentError(
            f"--only {', '.join(unknown)}: no such configuration in {MANIFEST}",
            target_files=["--only"],
            fix=f"Pass one of {', '.join(known)}",
        )
    return [run for run in manifest.runs if not only or run.config in only]


def _available(root: Path, pin: CheckerPin) -> str:
    """The ``java`` program once it starts and the checker file has its pinned content."""
    missing: list[str] = []
    setup: list[str] = []
    java, reason = find_java()
    if java is None:
        missing.append(reason)
        setup.append("install Java 11 or newer so that java -version works")
    checker = checker_problem(root, pin)
    if checker is not None:
        missing.append(checker[0])
        setup.append(checker[1])
    if java is None or missing:
        steps = "; ".join(setup)
        raise ModelCheckerUnavailableError(
            f"the model has not run: {'; '.join(missing)}", fix=f"{steps[0].upper()}{steps[1:]}"
        )
    return java


def _run(
    root: Path, pin: CheckerPin, java: str, source: ModelSource, runs: Sequence[Run], workers: int | None
) -> list[RunResult]:
    cpus = os.cpu_count() or 1
    parallel = min(len(runs), workers or max(1, min(DEFAULT_WORKERS, cpus // 2)))
    tlc = Tlc(java, checker_path(root, pin).resolve(), threads=max(1, cpus // parallel))
    try:
        return run_all(tlc, source.model_files, runs, parallel=parallel)
    except OSError as exc:
        raise ModelCheckerUnavailableError(
            f"the model has not run completely: a run could not be started: {exc}",
            fix="Make sure that Java starts and that the temporary directory is writable and has space, then rerun",
        ) from exc


def _entry(result: RunResult) -> Entry:
    run, outcome = result.run, result.outcome
    return Entry(run.config, run.module, run.expected, outcome.actual, round(result.seconds, 1), outcome.detail)


def _changed(root: Path, path: str, before: dict[str, str]) -> list[str]:
    """The inputs in the workspace that differ now from ``before``, the ones that ran."""
    try:
        source = load_source(root, path)
    except ModelUnreadableError:
        return [path]
    try:
        manifest = parse_manifest(source.files.get(MANIFEST))
    except ManifestFormatError:
        manifest = None
    try:
        pin = checker_pin(read_docs_config(root).models)
    except (AdvisoryError, ConfigError):
        pin = None
    after = run_inputs(source, manifest, pin)
    if manifest is None:  # its rules cannot be told; the manifest itself is what changed
        before = {name: digest for name, digest in before.items() if not name.startswith("rule:")}
    return changed_inputs(before, after)


def _problem(document_id: str, entries: Sequence[Entry], changed: Sequence[str]) -> AdvisoryError | None:
    unexpected = [entry for entry in entries if not entry.passed]
    if unexpected:
        named = "; ".join(f"{entry.config} expected {entry.expected}, got {entry.actual}" for entry in unexpected)
        details = [f"{entry.config}: {line}" for entry in unexpected for line in entry.detail]
        if changed:
            details.append(f"inputs changed during the run: {', '.join(changed)}")
        return ModelResultUnexpectedError(
            f"{len(unexpected)} of {len(entries)} runs of {document_id} gave an unexpected result: {named}; no run "
            "record was written",
            *details,
            fix=f"Correct the rule, the model or the manifest entry, then run {CHECK_COMMAND} {document_id}",
        )
    if changed:
        return ModelInputChangedError(
            f"inputs of {document_id} changed during the run: {', '.join(changed)}; no run record was written",
            fix=f"Finish editing the named inputs, then run {CHECK_COMMAND} {document_id}",
        )
    return None
