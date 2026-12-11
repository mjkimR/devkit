"""Stopping the Codex process group however the run ends early (AC-08, AC-12)."""

from __future__ import annotations

import os
import subprocess
import sys
import threading
import time

import pytest
from devkit_dispatch.features.codex.repositories import process


def _gone(pid: int) -> bool:
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline:
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return True
        time.sleep(0.05)
    return False


def test_an_interruption_right_after_the_start_stops_the_codex_group(monkeypatch: pytest.MonkeyPatch) -> None:
    started: list[subprocess.Popen[bytes]] = []
    real_popen = subprocess.Popen

    def popen(*args: object, **kwargs: object) -> subprocess.Popen[bytes]:
        started.append(real_popen(*args, **kwargs))  # type: ignore[call-overload]
        return started[-1]

    def interrupted_start(self: threading.Thread) -> None:
        raise KeyboardInterrupt

    monkeypatch.setattr(process.subprocess, "Popen", popen)
    monkeypatch.setattr(threading.Thread, "start", interrupted_start)
    command = [sys.executable, "-c", "import time; time.sleep(30)"]
    with pytest.raises(KeyboardInterrupt):
        process.run_codex(command, "x", None, lambda _raw: None)
    (codex,) = started
    assert codex.poll() is not None and _gone(codex.pid)


def test_an_interruption_at_the_first_statement_after_the_start_stops_the_codex_group(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    started: list[subprocess.Popen[bytes]] = []
    real_popen = subprocess.Popen

    def popen(*args: object, **kwargs: object) -> subprocess.Popen[bytes]:
        started.append(real_popen(*args, **kwargs))  # type: ignore[call-overload]
        return started[-1]

    def interrupted_thread(*_args: object, **_kwargs: object) -> threading.Thread:
        raise KeyboardInterrupt

    monkeypatch.setattr(process.subprocess, "Popen", popen)
    monkeypatch.setattr(process.threading, "Thread", interrupted_thread)
    command = [sys.executable, "-c", "import time; time.sleep(30)"]
    with pytest.raises(KeyboardInterrupt):
        process.run_codex(command, "x", None, lambda _raw: None)
    (codex,) = started
    assert codex.poll() is not None and _gone(codex.pid)
