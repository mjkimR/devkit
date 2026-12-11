"""Starting the Codex executable and streaming its standard output line by line.

Codex runs in a session of its own, so a timeout, an interruption, ``SIGTERM`` or ``SIGHUP`` stops it together with the
commands it started before devkit exits and releases its writer locks (only ``SIGKILL`` of devkit itself, which no
process can catch, leaves Codex running unlocked); the prompt is written on its standard input from a thread, so a long prompt never blocks reading its output, and its
standard error is drained into a bounded tail.
"""

from __future__ import annotations

import collections
import contextlib
import os
import shutil
import signal
import subprocess
import threading
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from types import FrameType
from typing import IO

from devkit_dispatch.features.codex.models.errors import CodexNotInstalledError
from devkit_dispatch.features.codex.models.run import TIMEOUT_EXIT_CODE

BIN_ENV = "DEVKIT_CODEX_BIN"
DEFAULT_BIN = "codex"
STDERR_TAIL = 30
_KILL_GRACE = 5.0
_STOP_SIGNALS = (signal.SIGTERM, signal.SIGHUP)


class _Stopped(BaseException):
    """Raised in the main thread by ``SIGTERM`` or ``SIGHUP`` while Codex runs, so its group is stopped first."""

    def __init__(self, signum: int) -> None:
        super().__init__(signum)
        self.signum = signum


def _raise_stopped(signum: int, _frame: FrameType | None) -> None:
    raise _Stopped(signum)


@contextlib.contextmanager
def _stop_signals() -> Iterator[None]:
    """Turn ``SIGTERM`` and ``SIGHUP`` into ``_Stopped`` for the block (main thread only; elsewhere a no-op)."""
    if threading.current_thread() is not threading.main_thread():
        yield
        return
    previous = {signum: signal.signal(signum, _raise_stopped) for signum in _STOP_SIGNALS}
    try:
        yield
    finally:
        for signum, handler in previous.items():
            signal.signal(signum, handler)


@dataclass(frozen=True)
class Completion:
    """How the Codex process ended: its exit status (``124`` after a timeout) and the tail of its standard error."""

    exit_code: int
    stderr: tuple[str, ...]
    timed_out: bool


def codex_executable() -> str:
    """The absolute path of the Codex executable (``DEVKIT_CODEX_BIN``, else ``codex`` on ``PATH``)."""
    name = os.environ.get(BIN_ENV, "").strip() or DEFAULT_BIN
    resolved = shutil.which(name)
    if resolved is None:
        raise CodexNotInstalledError(
            f"the Codex executable {name!r} was not found",
            f"Looked up {'DEVKIT_CODEX_BIN' if os.environ.get(BIN_ENV, '').strip() else 'codex on PATH'}",
        )
    return os.path.abspath(resolved)


def _signal_group(process: subprocess.Popen[bytes], signum: int) -> None:
    with contextlib.suppress(ProcessLookupError, PermissionError):
        os.killpg(process.pid, signum)


def _feed(stream: IO[bytes] | None, prompt: bytes) -> None:
    if stream is None:
        return
    with contextlib.suppress(OSError, ValueError):
        try:
            stream.write(prompt)
        finally:
            stream.close()


def _drain(stream: IO[bytes] | None, tail: collections.deque[str]) -> None:
    if stream is None:
        return
    with contextlib.suppress(OSError, ValueError):
        for raw in stream:
            tail.append(raw.decode("utf-8", errors="replace").rstrip("\r\n"))


def run_codex(
    command: list[str],
    prompt: str,
    timeout: int | None,
    on_line: Callable[[bytes], None],
) -> Completion:
    """Run ``command`` with ``prompt`` on standard input, passing each standard output line to ``on_line``.

    ``SIGTERM`` or ``SIGHUP`` stops the Codex process group, then exits with ``128 + <signal>``.
    """
    with _stop_signals():
        try:
            return _run(command, prompt, timeout, on_line)
        except _Stopped as stopped:
            raise SystemExit(128 + stopped.signum) from None


def _run(
    command: list[str],
    prompt: str,
    timeout: int | None,
    on_line: Callable[[bytes], None],
) -> Completion:
    data = prompt.encode("utf-8") if prompt.endswith("\n") else (prompt + "\n").encode("utf-8")
    tail: collections.deque[str] = collections.deque(maxlen=STDERR_TAIL)
    timed_out = threading.Event()
    threads: list[threading.Thread] = []
    timers: list[threading.Timer] = []
    finished = False
    try:
        process = subprocess.Popen(
            command,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            start_new_session=True,
        )
    except (FileNotFoundError, PermissionError) as exc:
        raise CodexNotInstalledError(f"the Codex executable {command[0]} cannot be started: {exc}") from exc
    # The try follows the start directly, so an interruption at any statement after it stops the Codex group.
    try:
        threads.extend(
            (
                threading.Thread(target=_feed, args=(process.stdin, data), daemon=True),
                threading.Thread(target=_drain, args=(process.stderr, tail), daemon=True),
            )
        )
        for thread in threads:
            thread.start()
        if timeout is not None:

            def expire() -> None:
                timed_out.set()
                _signal_group(process, signal.SIGTERM)
                kill = threading.Timer(_KILL_GRACE, _signal_group, args=(process, signal.SIGKILL))
                kill.daemon = True
                timers.append(kill)
                kill.start()

            timer = threading.Timer(timeout, expire)
            timer.daemon = True
            timers.append(timer)
            timer.start()
        assert process.stdout is not None
        for raw in process.stdout:
            on_line(raw)
        exit_code = process.wait()
        finished = True
    finally:
        for timer in list(timers):
            timer.cancel()
        if not finished:
            _signal_group(process, signal.SIGKILL)
            process.wait()
        with contextlib.suppress(OSError):
            if process.stdout is not None:
                process.stdout.close()
        for thread in threads:
            if thread.is_alive():
                thread.join(timeout=5)
    if timed_out.is_set():
        _signal_group(process, signal.SIGKILL)  # commands Codex started may outlive it
        return Completion(TIMEOUT_EXIT_CODE, tuple(tail), True)
    return Completion(exit_code, tuple(tail), False)
