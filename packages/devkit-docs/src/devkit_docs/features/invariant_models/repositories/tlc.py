"""Run TLC on copies of a model outside the workspace.

Every run gets a directory of its own with a copy of the model files, a temporary and a state directory: TLC writes
trace files beside the module, and parallel runs that share ``java.io.tmpdir`` abort. The directory goes when its run
ends, the common parent when all have ended.

One thread starts the processes and polls them. A signal (Ctrl-C, ``SIGTERM``, ``SIGHUP``) is only noted by its handler
and acted on by the loop, so it cannot arrive between a start and its bookkeeping: every process group is killed and the
copy removed before ``RunInterrupted`` leaves.
"""

from __future__ import annotations

import contextlib
import os
import shutil
import signal
import subprocess
import tempfile
import threading
import time
from collections import deque
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

from devkit_core.core.logs import get_logger

from devkit_docs.features.invariant_models.models.manifest import Run
from devkit_docs.features.invariant_models.models.outcome import Outcome, OutputScan, read_outcome, timed_out

INTERRUPTS = (signal.SIGINT, signal.SIGTERM, signal.SIGHUP)
_POLL_SECONDS = 0.05

_log = get_logger(__name__)


class RunInterrupted(SystemExit):
    """A signal ended the runs; left uncaught it exits ``128 + N``, as the signal would have."""

    def __init__(self, signum: int) -> None:
        super().__init__(128 + signum)
        self.signum = signum


@dataclass(frozen=True)
class RunResult:
    run: Run
    outcome: Outcome
    seconds: float


@dataclass(frozen=True)
class Tlc:
    """How to start TLC: the ``java`` program, the checker ``jar`` and the ``threads`` of one process."""

    java: str
    jar: Path
    threads: int

    def command(self, run: Run, directory: Path) -> list[str]:
        """The command of ``run`` whose own directory is ``directory``; it starts in the copy of the model files."""
        return [
            self.java,
            "-XX:+UseParallelGC",
            f"-Djava.io.tmpdir={directory / 'tmp'}",
            "-cp",
            str(self.jar),
            "tlc2.TLC",
            "-workers",
            str(self.threads),
            "-config",
            run.config,
            "-metadir",
            str(directory / "states"),
            f"{run.module}.tla",
        ]


@dataclass(frozen=True)
class _Process:
    run: Run
    directory: Path
    child: subprocess.Popen[bytes]
    started: float

    @property
    def seconds(self) -> float:
        return time.monotonic() - self.started

    def scan(self) -> OutputScan:
        with (self.directory / "output").open(encoding="utf-8", errors="replace") as lines:
            return OutputScan(lines)


class _Interrupts:
    """Note the first interrupting signal while the block runs. Only the main thread can install a handler, and a
    signal the caller ignores (``nohup``) stays ignored."""

    def __init__(self) -> None:
        self.signum = 0

    def _note(self, signum: int, _frame: object) -> None:
        self.signum = self.signum or signum

    @contextlib.contextmanager
    def noted(self) -> Iterator[None]:
        if threading.current_thread() is not threading.main_thread():
            yield
            return
        previous = {
            signum: signal.signal(signum, self._note)
            for signum in INTERRUPTS
            if signal.getsignal(signum) is not signal.SIG_IGN
        }
        try:
            yield
        finally:
            for signum, handler in previous.items():
                signal.signal(signum, handler if handler is not None else signal.SIG_DFL)


def outside_workspace(root: Path) -> bool:
    """Whether the system's temporary directory, which holds the copy, lies outside the workspace ``root``."""
    return not Path(tempfile.gettempdir()).resolve().is_relative_to(root.resolve())


def run_all(tlc: Tlc, files: Mapping[str, bytes], runs: Sequence[Run], *, parallel: int) -> list[RunResult]:
    """Run every one of ``runs`` on a copy of ``files``, at most ``parallel`` at a time; the results in their order.

    Raises ``RunInterrupted`` after a signal and ``OSError`` when a copy cannot be written or Java not be started. No
    process and no copy is left in any case.
    """
    interrupts = _Interrupts()
    results: dict[int, RunResult] = {}
    with (
        interrupts.noted(),
        tempfile.TemporaryDirectory(prefix="devkit-model-", ignore_cleanup_errors=True) as base,
    ):
        waiting = deque(enumerate(runs))
        active: dict[int, _Process] = {}
        try:
            while (waiting or active) and not interrupts.signum:
                while waiting and len(active) < parallel and not interrupts.signum:
                    position, run = waiting.popleft()
                    active[position] = _start(tlc, files, run, Path(base) / str(position))
                for position, process in list(active.items()):
                    outcome = _outcome(process)
                    if outcome is None:
                        continue
                    del active[position]
                    results[position] = RunResult(process.run, outcome, process.seconds)
                    _log.info("%s: %s after %.1fs", process.run.config, outcome.actual, process.seconds)
                    shutil.rmtree(process.directory, ignore_errors=True)
                if active:
                    time.sleep(_POLL_SECONDS)
        finally:
            for process in active.values():
                _kill(process.child)
    if interrupts.signum:
        raise RunInterrupted(interrupts.signum)
    return [results[position] for position in range(len(runs))]


def _start(tlc: Tlc, files: Mapping[str, bytes], run: Run, directory: Path) -> _Process:
    copy = directory / "model"
    for path in (copy, directory / "tmp", directory / "states"):
        path.mkdir(parents=True)
    for name, content in files.items():
        (copy / name).write_bytes(content)
    with (directory / "output").open("wb") as output:
        child = subprocess.Popen(
            tlc.command(run, directory),
            cwd=copy,
            stdin=subprocess.DEVNULL,
            stdout=output,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )
    return _Process(run, directory, child, time.monotonic())


def _outcome(process: _Process) -> Outcome | None:
    """The outcome of ``process`` once it has ended or passed its time limit, which ends it."""
    returncode = process.child.poll()
    if returncode is not None:
        return read_outcome(returncode, process.scan())
    if process.seconds < process.run.time_limit:
        return None
    _kill(process.child)
    return timed_out(process.run.time_limit, process.scan())


def _kill(child: subprocess.Popen[bytes]) -> None:
    """Kill the process group of ``child`` and reap it. Its ID names no other group: ``child`` is not reaped yet."""
    if child.returncode is None:
        with contextlib.suppress(ProcessLookupError, PermissionError):  # PermissionError: only zombies (macOS)
            os.killpg(child.pid, signal.SIGKILL)
        child.wait()
