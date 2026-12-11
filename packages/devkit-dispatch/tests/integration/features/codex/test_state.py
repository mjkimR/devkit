"""Writer locks, live run status files and the state directory across real processes (AC-08, AC-09)."""

from __future__ import annotations

import os
import signal
import stat
import subprocess
import sys
import time
from pathlib import Path

import pytest
from devkit_dispatch.features.codex.models.errors import CodexStateInvalidError, CodexWriterActiveError
from devkit_dispatch.features.codex.models.status import RunStatus
from devkit_dispatch.features.codex.repositories import state

HOLDER = """
import os, sys, time
from pathlib import Path
from devkit_dispatch.features.codex.models.errors import CodexWriterActiveError
from devkit_dispatch.features.codex.models.status import RunStatus
from devkit_dispatch.features.codex.repositories import state

directory, go, release, out, kind = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4]), sys.argv[5]
while not go.exists():
    time.sleep(0.001)
try:
    if kind == "lock":
        context = state.writer_lock(directory, "workspace", "/race/workspace")
    else:
        record = RunStatus(os.getpid(), "/held", "read-only", "m", "high", None, "t0", "t0")
        context = state.tracked_run(directory, record)
    with context:
        out.write_text(f"won {os.getpid()}")
        deadline = time.monotonic() + 30
        while not release.exists() and time.monotonic() < deadline:
            time.sleep(0.01)
except CodexWriterActiveError as error:
    out.write_text("lost " + error.message)
"""


def _wait_for(path: Path, timeout: float = 15) -> str:
    deadline = time.monotonic() + timeout
    while not (path.exists() and path.read_text()):
        assert time.monotonic() < deadline, f"no {path.name}"
        time.sleep(0.01)
    return path.read_text()


def _start(tmp_path: Path, directory: Path, name: str, kind: str = "lock") -> tuple[subprocess.Popen[bytes], Path]:
    out = tmp_path / f"{name}.out"
    command = [
        sys.executable,
        "-c",
        HOLDER,
        str(directory),
        str(tmp_path / "go"),
        str(tmp_path / "release"),
        str(out),
        kind,
    ]
    return subprocess.Popen(command), out


@pytest.fixture
def directory(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    path = tmp_path / "state"
    monkeypatch.setenv(state.STATE_ENV, str(path))
    return state.state_dir()


def test_a_second_writer_in_the_same_process_is_refused_naming_the_holder(directory: Path) -> None:
    with state.writer_lock(directory, "workspace", "/w"):
        with pytest.raises(CodexWriterActiveError) as caught, state.writer_lock(directory, "workspace", "/w"):
            pass
        assert str(os.getpid()) in caught.value.message
        assert caught.value.code == "CODEX_WRITER_ACTIVE"
        with state.writer_lock(directory, "workspace", "/other"), state.writer_lock(directory, "session", "/w"):
            pass
    with state.writer_lock(directory, "workspace", "/w"):
        pass


def test_two_racing_processes_leave_exactly_one_writer(tmp_path: Path, directory: Path) -> None:
    processes = [_start(tmp_path, directory, name) for name in ("a", "b")]
    try:
        (tmp_path / "go").touch()
        outcomes = [_wait_for(out) for _, out in processes]
        winners = [text for text in outcomes if text.startswith("won ")]
        losers = [text for text in outcomes if text.startswith("lost ")]
        assert len(winners) == 1 and len(losers) == 1, outcomes
        assert f"process {winners[0].removeprefix('won ')}" in losers[0]
    finally:
        (tmp_path / "release").touch()
        for process, _ in processes:
            process.wait(timeout=15)


def test_the_lock_is_reacquired_after_the_holder_dies_without_cleanup(tmp_path: Path, directory: Path) -> None:
    (tmp_path / "go").touch()
    process, out = _start(tmp_path, directory, "holder")
    _wait_for(out)
    with (
        pytest.raises(CodexWriterActiveError, match=f"process {process.pid}"),
        state.writer_lock(directory, "workspace", "/race/workspace"),
    ):
        pass
    process.send_signal(signal.SIGKILL)
    process.wait(timeout=15)
    locks = list(directory.glob("workspace-*.lock"))
    assert len(locks) == 1  # left behind by the killed holder
    with state.writer_lock(directory, "workspace", "/race/workspace"):
        assert locks[0].stat().st_mode & 0o777 == 0o600


def _record(workspace: str = "/w") -> RunStatus:
    return RunStatus(os.getpid(), workspace, "workspace-write", "gpt-6-luna", "high", None, "t0", "t0")


def test_a_live_run_is_listed_and_its_files_go_with_it(directory: Path) -> None:
    assert state.live_runs(directory) == []
    with state.tracked_run(directory, _record()) as status:
        (published,) = directory.glob("run-*.json")
        assert published.stat().st_mode & 0o777 == 0o600
        status.update(status.record.observed("turn.started", None, "thr-1", "t1"))
        (run,) = state.live_runs(directory)
        assert (run.pid, run.session_id, run.event_counts) == (os.getpid(), "thr-1", {"turn.started": 1})
        assert state.live_runs(directory, Path("/elsewhere")) == []
        with state.tracked_run(directory, _record("/v")):
            assert sorted(run.workspace for run in state.live_runs(directory)) == ["/v", "/w"]
    assert list(directory.iterdir()) == []


def test_the_status_of_an_ended_process_is_stale_and_removed(tmp_path: Path, directory: Path) -> None:
    (tmp_path / "go").touch()
    process, out = _start(tmp_path, directory, "run", kind="status")
    _wait_for(out)
    assert [run.pid for run in state.live_runs(directory)] == [process.pid]
    process.send_signal(signal.SIGKILL)
    process.wait(timeout=15)
    assert len(list(directory.glob("run-*"))) == 2  # no cleanup ran
    assert state.live_runs(directory) == []
    assert list(directory.glob("run-*")) == []


def test_malformed_status_files_are_skipped(directory: Path) -> None:
    with state.tracked_run(directory, _record()) as status:
        status.status_path.write_text("{incomplete")
        assert state.live_runs(directory) == []
    orphan = directory / "run-orphan.json"
    orphan.write_text("{}")
    assert state.live_runs(directory) == []
    assert not orphan.exists()


def test_the_state_directory_is_private(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(state.STATE_ENV, raising=False)
    monkeypatch.setattr(state.tempfile, "gettempdir", lambda: str(tmp_path))
    created = state.state_dir()
    assert created == tmp_path / f"devkit-codex-{os.getuid()}"
    assert stat.S_IMODE(created.stat().st_mode) == 0o700
    created.chmod(0o755)
    assert stat.S_IMODE(state.state_dir().stat().st_mode) == 0o700

    blocker = tmp_path / "file"
    blocker.write_text("x")
    monkeypatch.setenv(state.STATE_ENV, str(blocker))
    with pytest.raises(CodexStateInvalidError) as caught:
        state.state_dir()
    assert caught.value.code == "CODEX_STATE_INVALID"
    missing = tmp_path / "missing"
    monkeypatch.setenv(state.STATE_ENV, str(missing))
    assert state.state_dir(create=False) == missing and not missing.exists()
