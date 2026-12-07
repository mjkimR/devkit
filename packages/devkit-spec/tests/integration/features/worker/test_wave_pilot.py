"""Matched two-consumer pilot on three completed Units with recorded Planning sizes."""

from __future__ import annotations

import hashlib
import json
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier, BrokenBarrierError
from time import perf_counter_ns

import pytest

from devkit_spec.base.errors import WaveGraphInvalidError, WaveOverlapError, WaveReservedOutputError
from devkit_spec.features.entrypoints.repositories.bundle import parse_boundaries
from devkit_spec.features.worker.services.wave_paths import check_wave_paths
from devkit_spec.features.worker.usecases.check_wave import CheckWaveUseCase

UNITS = Path(__file__).resolve().parents[6] / "specs" / "2026-11"
FIXTURES = [
    ("S", "20261104-proposal-scaffold-and-handoff-pointers"),
    ("M", "20261104-namespace-steering"),
    ("L", "20261110-partial-adr-supersession-statements"),
]
OUTPUTS = ("coverage.json", "boundaries.json")


def graph(second: str = "boundaries.json") -> str:
    tasks = [
        (1, "T-01", "interface.json", "none"),
        (2, "T-02", "coverage.json", "T-01"),
        (2, "T-03", second, "T-01"),
    ]
    lines = []
    wave = 0
    for number, task, path, requires in tasks:
        if number != wave:
            lines.append(f"## Wave {number}")
            wave = number
        lines.extend(
            [
                f"- [ ] [{task}] Produce {path}",
                f"  - **_Boundary**: {path}",
                "  - _Requirements: AC-01_",
                f"  - _Depends-On: {requires}_",
                "  - _Exit-Check: validate combined reports_",
            ]
        )
    return "\n".join(lines) + "\n"


def build_interface(task_text: str, directory: Path) -> Path:
    tasks = parse_boundaries(task_text)
    assert tasks and all(task.requirements and task.values for task in tasks)
    interface = directory / "interface.json"
    interface.write_text(json.dumps({t.index: {"coverage": t.requirements, "boundaries": t.values} for t in tasks}))
    return interface


def consume(interface: Path, destination: Path, barrier: Barrier | None = None) -> tuple[int, int]:
    start = perf_counter_ns()
    rows = {index: fields[destination.stem] for index, fields in json.loads(interface.read_text()).items()}
    with destination.open("x", encoding="utf-8") as stream:
        # Both open files must coexist before either concurrent writer can finish.
        if barrier is not None:
            barrier.wait(timeout=10)
        stream.write(json.dumps(rows, sort_keys=True) + "\n")
    return start, perf_counter_ns()


def combined(directory: Path, spec: str) -> bytes:
    coverage, boundaries = (json.loads((directory / name).read_bytes()) for name in OUTPUTS)
    assert coverage.keys() == boundaries.keys()
    assert all(coverage.values()) and all(boundaries.values())
    assert {ac for values in coverage.values() for ac in values} == set(re.findall(r"^### \[(AC-\d+)\]", spec, re.M))
    return b"\0".join((directory / name).read_bytes() for name in OUTPUTS)


@pytest.mark.parametrize(("size", "slug"), FIXTURES, ids=["S", "M", "L"])
def test_matched_serial_and_wave_consumers(tmp_path: Path, size: str, slug: str) -> None:
    source = UNITS / slug
    assert f"size {size}" in (source / "decisions/01-gate-plan-intent.yaml").read_text()
    spec = (source / "spec.md").read_text()
    task_text = (source / "tasks.md").read_text()
    assert CheckWaveUseCase().execute(UNITS, Path(slug)) == "sequential"
    # Both schedules start from these exact immutable inputs and the same verified reader.
    source_hash = hashlib.sha256(spec.encode() + b"\0" + task_text.encode()).hexdigest()
    results = []
    for mode in ("serial", "wave"):
        directory = tmp_path / mode
        unit = directory / "unit"
        unit.mkdir(parents=True)
        (unit / "tasks.md").write_text(graph())
        assert CheckWaveUseCase().execute(directory, unit) == "valid"
        start = perf_counter_ns()
        interface = build_interface(task_text, directory)
        paths = [directory / name for name in OUTPUTS]
        if mode == "serial":
            intervals = [consume(interface, path) for path in paths]
            assert intervals[0][1] <= intervals[1][0]
        else:
            barrier = Barrier(len(paths))
            with ThreadPoolExecutor(max_workers=len(paths)) as pool:
                jobs = [pool.submit(consume, interface, path, barrier) for path in paths]
                intervals = [job.result(timeout=15) for job in jobs]
            assert max(a for a, _ in intervals) < min(b for _, b in intervals)
        assert {f.name for f in directory.iterdir() if f.is_file()} == {*OUTPUTS, "interface.json"}
        result = combined(directory, spec)
        elapsed_ms = (perf_counter_ns() - start) / 1_000_000
        results.append(result)
        # Consumers read the verified interface. Neither schedule reads prior diffs.
        print(
            f"PILOT {size} {mode} elapsed_ms={elapsed_ms:.3f} prior_diffs_reloaded=0 "
            f"source_sha256={source_hash} reports_sha256={hashlib.sha256(result).hexdigest()}"
        )
    assert results[0] == results[1]


def test_dispatch_refusals_on_consumer_assignments(tmp_path: Path) -> None:
    unit = tmp_path / "unit"
    unit.mkdir()
    manifest = unit / "tasks.md"
    check = CheckWaveUseCase()
    (tmp_path / "alias").symlink_to(tmp_path, target_is_directory=True)
    for second, error in [("alias/coverage.json", WaveOverlapError), ("unit/tasks.md", WaveReservedOutputError)]:
        manifest.write_text(graph(second))
        with pytest.raises(error):
            check.execute(tmp_path, unit)
    prefix = graph() + "\n## Wave handoffs\n"
    manifest.write_text(prefix + "- [ ] stray task\n")
    with pytest.raises(WaveGraphInvalidError):
        check.execute(tmp_path, unit)
    manifest.write_text(prefix + "```markdown\n- [ ] stray task\n```\n")
    assert check.execute(tmp_path, unit) == "valid"
    # After static admission, the proposed tool configuration adds one shared output to both writers.
    with pytest.raises(WaveOverlapError):
        check_wave_paths(
            tmp_path,
            unit,
            [
                (2, "T-02", "coverage.json"),
                (2, "T-02", "generated/index"),
                (2, "T-03", "boundaries.json"),
                (2, "T-03", "generated/index"),
            ],
        )


def test_interrupted_consumer_and_combined_failure(tmp_path: Path) -> None:
    source = UNITS / FIXTURES[0][1]
    interface = build_interface((source / "tasks.md").read_text(), tmp_path)
    spec = (source / "spec.md").read_text()
    coverage, boundaries = [tmp_path / name for name in OUTPUTS]
    consume(interface, coverage)
    # Interrupt after opening the second report. The writer returns no valid complete report.
    rendezvous = Barrier(2)
    with ThreadPoolExecutor(max_workers=1) as pool:
        result = pool.submit(consume, interface, boundaries, rendezvous)
        rendezvous.abort()
        with pytest.raises(BrokenBarrierError):
            result.result(timeout=15)
    with pytest.raises(json.JSONDecodeError):
        combined(tmp_path, spec)
    assert boundaries.read_bytes() == b""
    # The two reports now pass individual JSON checks, but disagree on the task interface.
    boundaries.write_text(json.dumps({"99": ["standalone"]}))
    with pytest.raises(AssertionError):
        combined(tmp_path, spec)
    boundaries.unlink()
    consume(interface, boundaries)
    assert combined(tmp_path, spec)
