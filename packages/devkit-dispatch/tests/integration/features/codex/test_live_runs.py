"""Live runs from separate processes: writer locks and ``devkit codex status`` (AC-08, AC-09)."""

from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
import time
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

import pytest
from click.testing import CliRunner, Result
from devkit_dist.cli import cli
from dispatchsupport.codex import SECRET_COMMAND, SECRET_MESSAGE, SECRET_OUTPUT, SESSION, CodexStub, init_repo

PROMPT = "PROMPT_TEXT_THAT_MUST_NOT_PERSIST"


def _invoke(*args: str) -> Result:
    return CliRunner().invoke(cli, ["codex", *args])


def _status(*args: str) -> list[dict[str, Any]]:
    result = _invoke("status", "--format", "json", *args)
    assert result.exit_code == 0, result.output
    return json.loads(result.stdout)["runs"]


@contextmanager
def _held_run(stub: CodexStub, *args: str) -> Iterator[subprocess.Popen[str]]:
    """``devkit codex <args>`` in its own process with the stub holding before its final message."""
    env = {**stub.env, "STUB_MODE": "hold"}
    command = [sys.executable, "-m", "devkit_dist", "codex", *args, "--prompt", PROMPT, "--format", "json"]
    with subprocess.Popen(command, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) as process:
        try:
            deadline = time.monotonic() + 20
            while not any(run["pid"] == process.pid and run["last_item"] == "agent_message" for run in _status()):
                assert process.poll() is None, process.communicate()
                assert time.monotonic() < deadline, "the held run never reported its first message"
                time.sleep(0.02)
            yield process
        finally:
            stub.release.touch()
            if process.poll() is None:
                process.communicate(timeout=20)


def _args(action: list[str], workdir: Path, sandbox: str = "workspace-write") -> list[str]:
    return [*action, "--cd", str(workdir), "--sandbox", sandbox, "--model", "gpt-test", "--effort", "high"]


def test_status_lists_a_live_run_without_text(codex_stub: CodexStub, tmp_path: Path) -> None:
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    assert _status() == []
    assert _invoke("status").stdout == "[OK: no live Codex runs]\n"
    with _held_run(codex_stub, *_args(["run"], workspace)) as process:
        (run,) = _status()
        assert run["pid"] == process.pid
        assert (run["workspace"], run["sandbox"], run["model"], run["effort"]) == (
            str(workspace.resolve()),
            "workspace-write",
            "gpt-test",
            "high",
        )
        assert run["session_id"] == SESSION
        assert run["started_at"] <= run["updated_at"]
        assert run["event_counts"]["item.completed"] == 2 and run["event_counts"]["item.started"] == 1
        assert (run["last_event"], run["last_item"]) == ("item.completed", "agent_message")
        assert _status("--cd", str(workspace)) == [run]
        assert _status("--cd", str(tmp_path)) == []
        text = _invoke("status").stdout
        assert text.startswith(f"[CODEX_STATUS: {process.pid} session_id={SESSION} ")
        stored = b"".join(path.read_bytes() for path in codex_stub.state.iterdir() if path.is_file())
        for secret in (PROMPT, SECRET_COMMAND, SECRET_OUTPUT[:30], SECRET_MESSAGE):
            assert secret.encode() not in stored
            assert secret not in text
        assert list(workspace.iterdir()) == []
    assert process.returncode == 0
    assert _status() == []


def test_one_live_writer_per_workspace(codex_stub: CodexStub, tmp_path: Path) -> None:
    repo = init_repo(tmp_path / "repo")
    with _held_run(codex_stub, *_args(["run"], repo)) as process:
        second = _invoke(*_args(["run"], repo), "--prompt", "x", "--format", "json")
        assert second.exit_code == 2
        error = json.loads(second.stdout)["error"]
        assert error["code"] == "CODEX_WRITER_ACTIVE"
        assert f"process {process.pid}" in error["message"]
        calls = len(codex_stub.calls())
        # A read-only run and a Codex --worktree run take no workspace lock.
        assert _invoke(*_args(["run"], repo, "read-only"), "--prompt", "x").exit_code == 0
        assert _invoke(*_args(["run"], repo), "--worktree", "--prompt", "x").exit_code == 0
        assert len(codex_stub.calls()) == calls + 2
    assert _invoke(*_args(["run"], repo), "--prompt", "x").exit_code == 0


def test_one_live_resume_per_session(codex_stub: CodexStub, tmp_path: Path) -> None:
    first, second = tmp_path / "first", tmp_path / "second"
    first.mkdir()
    second.mkdir()
    with _held_run(codex_stub, *_args(["resume", SESSION], first, "read-only")) as process:
        result = _invoke(*_args(["resume", SESSION], second, "read-only"), "--prompt", "x", "--format", "json")
        assert result.exit_code == 2
        error = json.loads(result.stdout)["error"]
        assert error["code"] == "CODEX_WRITER_ACTIVE" and f"process {process.pid}" in error["message"]
        assert _invoke(*_args(["resume", "thr-other"], second, "read-only"), "--prompt", "x").exit_code == 0


@pytest.mark.parametrize("action", [["run"], ["resume", SESSION]])
def test_racing_writers_leave_exactly_one(codex_stub: CodexStub, tmp_path: Path, action: list[str]) -> None:
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    env = {**codex_stub.env, "STUB_MODE": "hold"}
    command = [
        sys.executable,
        "-m",
        "devkit_dist",
        "codex",
        *_args(action, workspace),
        "--prompt",
        "x",
        "--format",
        "json",
    ]
    processes = [
        subprocess.Popen(command, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) for _ in range(2)
    ]
    try:
        deadline = time.monotonic() + 20
        while not (_status() and any(process.poll() is not None for process in processes)):
            assert time.monotonic() < deadline
            time.sleep(0.02)
        loser = next(process for process in processes if process.poll() is not None)
        winner = next(process for process in processes if process is not loser)
        error = json.loads(loser.communicate()[0])["error"]
        assert error["code"] == "CODEX_WRITER_ACTIVE" and f"process {winner.pid}" in error["message"]
        assert [run["pid"] for run in _status()] == [winner.pid]
    finally:
        codex_stub.release.touch()
        for process in processes:
            process.communicate(timeout=20)
    assert len(codex_stub.calls()) == 1


def _run_once(workspace: Path) -> Result:
    return _invoke(*_args(["run"], workspace), "--prompt", "x", "--format", "json")


def test_a_killed_holder_releases_its_lock_and_leaves_no_listed_run(codex_stub: CodexStub, tmp_path: Path) -> None:
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    with _held_run(codex_stub, *_args(["run"], workspace)) as process:
        process.send_signal(signal.SIGKILL)
        process.wait(timeout=20)
        assert _status() == []
        # The lock lives exactly as long as the devkit process (SIGKILL cannot stop the Codex group first).
        result = _run_once(workspace)
        assert result.exit_code == 0, result.output


def test_a_process_left_behind_by_a_run_holds_no_lock(
    codex_stub: CodexStub, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    codex_stub.mode(monkeypatch, "daemon")
    pids = tmp_path / "pids"
    monkeypatch.setenv("STUB_PIDS", str(pids))
    assert _run_once(workspace).exit_code == 0
    daemon = int(pids.read_text())
    try:
        assert _run_once(workspace).exit_code == 0
    finally:
        os.kill(daemon, signal.SIGKILL)


@pytest.mark.parametrize("signum", [signal.SIGTERM, signal.SIGHUP])
def test_a_terminated_devkit_stops_codex_and_frees_the_workspace(
    codex_stub: CodexStub, tmp_path: Path, signum: int
) -> None:
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    with _held_run(codex_stub, *_args(["run"], workspace)) as process:
        process.send_signal(signum)
        process.wait(timeout=20)
        assert process.returncode == 128 + signum
        assert _status() == []
        # devkit stopped the Codex group before it exited and released its lock, so a new writer starts at once.
        assert len(codex_stub.calls()) == 1
        result = _run_once(workspace)
        assert result.exit_code == 0, result.output
