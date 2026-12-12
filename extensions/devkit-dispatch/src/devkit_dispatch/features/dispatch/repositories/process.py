"""Supervise one private bridge over nonblocking POSIX pipes."""

from __future__ import annotations

import json
import os
import re
import select
import signal
import subprocess
from collections.abc import Callable, Iterator
from contextlib import contextmanager, suppress
from pathlib import Path
from time import monotonic

from devkit_dispatch.features.dispatch.models import Failure, Launch

_BRIDGE = Path(__file__).with_name("bridge.mjs")
_MAX_LINE = 16 * 1024 * 1024  # Includes an 8 MiB artifact in base64.
_ERRORS = ("DISPATCH_SETUP", "DISPATCH_SESSION", "DISPATCH_MODEL", "DISPATCH_TRANSPORT", "DISPATCH_STOPPED")
_REASONS = ("end_turn", "cancelled", "max_tokens", "max_turn_requests", "refusal")


class _Channel:
    """Recheck the owner's deadline and stop marker even on partial lines and large writes."""

    def __init__(self, child: subprocess.Popen[bytes], deadline: float, stopping: Callable[[], bool]) -> None:
        assert child.stdin and child.stdout
        self.child = child
        self.reader = child.stdout.fileno()
        self.writer = child.stdin.fileno()
        os.set_blocking(self.reader, False)
        os.set_blocking(self.writer, False)
        self.buffer = bytearray()
        self.deadline = deadline
        self.stopping = stopping

    def interval(self) -> float:
        remaining = self.deadline - monotonic()
        if remaining <= 0:
            raise Failure("DISPATCH_TIMEOUT")
        if self.stopping():
            raise Failure("DISPATCH_STOPPED")
        return min(0.1, remaining)

    def _wait(self, fd: int, mask: int) -> None:
        poll = select.poll()
        poll.register(fd, mask)
        while not poll.poll(self.interval() * 1000):
            pass

    def send(self, data: bytes) -> None:
        view = memoryview(data)
        while view:
            self._wait(self.writer, select.POLLOUT)
            with suppress(BlockingIOError):
                view = view[os.write(self.writer, view) :]

    def line(self, limit: int = _MAX_LINE) -> bytes:
        self.interval()
        start = 0
        while True:
            end = self.buffer.find(b"\n", start)
            if 0 <= end <= limit:
                line = bytes(self.buffer[:end])
                del self.buffer[: end + 1]
                return line
            start = len(self.buffer)
            if start > limit:
                raise Failure("DISPATCH_TRANSPORT")
            self._wait(self.reader, select.POLLIN)
            try:
                chunk = os.read(self.reader, 65536)
            except BlockingIOError:
                continue
            if not chunk:
                raise Failure("DISPATCH_TRANSPORT")
            self.buffer.extend(chunk)

    def event(self) -> dict[str, object]:
        message = json.loads(self.line().decode("utf-8"))
        if isinstance(message, dict):
            if message.get("type") != "error":
                return message
            code = message.get("code")
            if isinstance(code, str) and code in _ERRORS:
                raise Failure(code)
        raise Failure("DISPATCH_TRANSPORT")

    def finish(self) -> None:
        if self.buffer:
            raise Failure("DISPATCH_TRANSPORT")
        self._wait(self.reader, select.POLLIN)
        if os.read(self.reader, 1):
            raise Failure("DISPATCH_TRANSPORT")
        while True:
            with suppress(subprocess.TimeoutExpired):
                if self.child.wait(timeout=self.interval()) != 0:
                    raise Failure("DISPATCH_TRANSPORT")
                return


@contextmanager
def _channel(
    command: list[str], cwd: Path, env: dict[str, str], deadline: float, stopping: Callable[[], bool]
) -> Iterator[_Channel]:
    if monotonic() >= deadline:
        raise Failure("DISPATCH_TIMEOUT")
    if stopping():
        raise Failure("DISPATCH_STOPPED")
    try:
        child = subprocess.Popen(
            command,
            cwd=cwd,
            env=env,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
    except (OSError, ValueError):
        raise Failure("DISPATCH_SETUP") from None
    try:
        yield _Channel(child, deadline, stopping)
    finally:
        # Signal only our own group while the unreaped leader still reserves its PID.
        if child.returncode is None:
            with suppress(ProcessLookupError, PermissionError):
                os.killpg(child.pid, signal.SIGKILL)
            child.wait(timeout=2)
        if child.stdin:
            child.stdin.close()
        if child.stdout:
            child.stdout.close()


def _check_node(launch: Launch, cwd: Path, deadline: float, stopping: Callable[[], bool]) -> None:
    try:
        with _channel([launch.node, "--version"], cwd, launch.env, deadline, stopping) as probe:
            match = re.fullmatch(rb"v(\d+)\.(\d+)\.\d+", probe.line(64))
            if not match or (int(match[1]), int(match[2])) < (22, 13):
                raise Failure("DISPATCH_SETUP")
            probe.finish()
    except Failure as error:
        if error.code == "DISPATCH_TRANSPORT":
            raise Failure("DISPATCH_SETUP") from None
        raise


def _response(channel: _Channel, receive: Callable[[dict[str, object]], None]) -> str:
    while True:
        event = channel.event()
        match event:
            case {"type": "text", "text": str()} | {"type": "artifact", "kind": str()}:
                receive(event)
            case {"type": "done", "stopReason": str(reason)} if reason in _REASONS:
                receive(event)
                return reason
            case _:
                raise Failure("DISPATCH_TRANSPORT")


def execute(
    launch: Launch,
    cwd: Path,
    output: Path,
    payload: dict[str, object],
    deadline: float,
    stopping: Callable[[], bool],
    receive: Callable[[dict[str, object]], None],
) -> str:
    """Publish ready before allowing submission, then require a matching reply and clean exit."""
    try:
        _check_node(launch, cwd, deadline, stopping)
        env = {**launch.env, "DISPATCH_OUTPUT_DIR": str(output)}
        with _channel([launch.node, str(_BRIDGE)], cwd, env, deadline, stopping) as channel:
            channel.send(json.dumps(payload, ensure_ascii=False).encode("utf-8") + b"\n")
            ready = channel.event()
            backend = ready.get("backend")
            if ready.get("type") != "ready" or not isinstance(backend, str) or not backend.strip():
                raise Failure("DISPATCH_TRANSPORT")
            if payload.get("backend") not in (None, backend):
                raise Failure("DISPATCH_SESSION")
            receive(ready)
            # This control line is smaller than POSIX PIPE_BUF. A nonblocking pipe
            # accepts it atomically or writes nothing. Never undo an uncertain submission.
            try:
                channel.send(b'{"type":"go"}\n')
            except (Failure, OSError):
                receive({"type": "unsent"})
                raise
            try:
                reason = _response(channel, receive)
            except Failure as error:
                if error.code in ("DISPATCH_TIMEOUT", "DISPATCH_STOPPED"):
                    channel.deadline = monotonic() + 2
                    channel.stopping = lambda: False
                    with suppress(Failure, OSError, ValueError, RecursionError):
                        with suppress(BrokenPipeError):
                            channel.send(b'{"type":"cancel"}\n')
                        _response(channel, receive)
                raise
            channel.finish()
            return reason
    except (OSError, ValueError, RecursionError, subprocess.TimeoutExpired):
        raise Failure("DISPATCH_TRANSPORT") from None
