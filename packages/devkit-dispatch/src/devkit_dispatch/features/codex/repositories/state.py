"""Run state of ``devkit codex``: the private state directory, writer locks and live run status files.

The state directory is ``DEVKIT_CODEX_STATE_DIR``, else ``<tempdir>/devkit-codex-<uid>``; it is created ``0700`` and
must be a directory owned by the current user that no other user can write. It holds:

- ``workspace-<digest>.lock`` and ``session-<digest>.lock``: writer locks, one per resolved workspace path or resumed
  session ID (``<digest>`` is the first 32 hex digits of its SHA-256). A run holds ``fcntl.flock(LOCK_EX | LOCK_NB)``
  on it for its whole life, so the kernel releases it when the process ends, however it ends; the file records the
  holder's process ID as information only and is never removed (removing a locked file would let two writers start).
- ``run-<id>.lock`` and ``run-<id>.json``: one live run. The run holds an exclusive lock on its ``.lock`` file and
  replaces its ``.json`` status atomically (``os.replace``); a status file whose lock is no longer held is stale, and
  ``live_runs`` skips and removes it. Every file is created ``0600``.
"""

from __future__ import annotations

import contextlib
import fcntl
import hashlib
import json
import os
import stat
import tempfile
import time
import uuid
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import IO

from devkit_core.core.logs import get_logger

from devkit_dispatch.features.codex.models.errors import CodexStateInvalidError, CodexWriterActiveError
from devkit_dispatch.features.codex.models.status import RunStatus

STATE_ENV = "DEVKIT_CODEX_STATE_DIR"
_RUN_PREFIX = "run-"
_STATUS_LIMIT = 65536
_HOLDER_WAIT = 0.5  # seconds a refused writer waits for the holder to record its process ID

LOG = get_logger(__name__)


def default_state_dir() -> Path:
    return Path(tempfile.gettempdir()) / f"devkit-codex-{os.getuid()}"


def state_dir(*, create: bool = True) -> Path:
    """The private state directory, created ``0700`` when ``create``; ``CODEX_STATE_INVALID`` when it is unusable.

    Without ``create`` a missing directory is returned as it is (there is no live run to read).
    """
    raw = os.environ.get(STATE_ENV, "")
    path = Path(raw).expanduser() if raw.strip() else default_state_dir()
    if not path.is_absolute():
        path = Path.cwd() / path
    if create:
        try:
            path.mkdir(mode=0o700, parents=True, exist_ok=True)
        except OSError as exc:
            raise CodexStateInvalidError(
                f"the Codex state directory {path} cannot be created: {exc}", target_files=[str(path)]
            ) from exc
    try:
        info = path.lstat()
    except FileNotFoundError:
        if create:
            raise CodexStateInvalidError(
                f"the Codex state directory {path} vanished", target_files=[str(path)]
            ) from None
        return path
    except OSError as exc:
        raise CodexStateInvalidError(
            f"the Codex state directory {path} cannot be read: {exc}", target_files=[str(path)]
        ) from exc
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid():
        raise CodexStateInvalidError(
            f"the Codex state directory {path} is not a directory owned by the current user", target_files=[str(path)]
        )
    if info.st_mode & 0o077:
        try:
            path.chmod(0o700)
        except OSError as exc:
            raise CodexStateInvalidError(
                f"the Codex state directory {path} is open to other users and cannot be made private: {exc}",
                target_files=[str(path)],
            ) from exc
    return path


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8", errors="surrogateescape")).hexdigest()[:32]


def _open_private(path: Path, flags: int) -> int:
    return os.open(path, flags | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0), 0o600)


def _holder_pid(fd: int) -> int | None:
    deadline = time.monotonic() + _HOLDER_WAIT
    while True:
        with contextlib.suppress(OSError, ValueError):
            data = json.loads(os.pread(fd, 4096, 0) or b"null")
            pid = data.get("pid") if isinstance(data, dict) else None
            if type(pid) is int and pid > 0:
                return pid
        if time.monotonic() >= deadline:
            return None
        time.sleep(0.01)


@contextlib.contextmanager
def writer_lock(directory: Path, namespace: str, key: str) -> Iterator[int]:
    """Hold the writer lock of ``key`` (a workspace path or session ID) for the ``with`` block; yields its descriptor.

    ``CODEX_WRITER_ACTIVE`` names the holder's process ID when another live process holds it. The lock is released
    when the block ends or the process exits; the descriptor is close-on-exec, so no child keeps it.
    """
    path = directory / f"{namespace}-{_digest(key)}.lock"
    try:
        fd = _open_private(path, os.O_RDWR | os.O_CREAT)
    except OSError as exc:
        raise CodexStateInvalidError(
            f"the writer lock {path} cannot be opened: {exc}", target_files=[str(path)]
        ) from exc
    try:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            if not isinstance(exc, BlockingIOError):
                raise CodexStateInvalidError(
                    f"the writer lock {path} cannot be locked on this file system: {exc}", target_files=[str(path)]
                ) from exc
            pid = _holder_pid(fd)
            holder = f"process {pid}" if pid is not None else "another process"
            raise CodexWriterActiveError(
                f"another live Codex run ({holder}) holds the writer lock of {namespace} {key}",
                f"Holder process ID: {pid if pid is not None else 'unknown'}",
                target_files=[key] if namespace == "workspace" else [],
                retry_after=f"process {pid} exits" if pid is not None else "the other Codex run ends",
            ) from None
        os.ftruncate(fd, 0)
        os.pwrite(fd, json.dumps({"pid": os.getpid(), "started_at": _now()}).encode("ascii") + b"\n", 0)
        yield fd
    finally:
        os.close(fd)


@dataclass
class RunStatusFile:
    """The status file of one live run; ``update`` never raises (status is observability, never the run's fate)."""

    directory: Path
    run_id: str
    record: RunStatus
    _lock: int | None = None

    @property
    def status_path(self) -> Path:
        return self.directory / f"{_RUN_PREFIX}{self.run_id}.json"

    @property
    def lock_path(self) -> Path:
        return self.directory / f"{_RUN_PREFIX}{self.run_id}.lock"

    def _write(self) -> None:
        temp = self.directory / f".{_RUN_PREFIX}{self.run_id}.tmp"
        data = json.dumps(self.record.to_dict(), ensure_ascii=True, separators=(",", ":")).encode("ascii")
        fd = _open_private(temp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC)
        try:
            os.write(fd, data)
        finally:
            os.close(fd)
        os.replace(temp, self.status_path)

    def update(self, record: RunStatus, *, persist: bool = True) -> None:
        """Keep ``record``; write it unless ``persist`` is false (a frequent event the next milestone carries)."""
        self.record = record
        if not persist:
            return
        try:
            self._write()
        except OSError as exc:
            LOG.debug("status update of run %s failed: %s", self.run_id, exc)

    def close(self) -> None:
        for path in (self.status_path, self.directory / f".{_RUN_PREFIX}{self.run_id}.tmp", self.lock_path):
            with contextlib.suppress(OSError):
                path.unlink()
        if self._lock is not None:
            os.close(self._lock)
            self._lock = None


@contextlib.contextmanager
def tracked_run(directory: Path, record: RunStatus) -> Iterator[RunStatusFile]:
    """Publish ``record`` as a live run for the ``with`` block; its files are removed when the block ends."""
    status = RunStatusFile(directory, uuid.uuid4().hex, record)
    try:
        status._lock = _open_private(status.lock_path, os.O_RDWR | os.O_CREAT | os.O_EXCL)
        fcntl.flock(status._lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        status._write()
    except OSError as exc:
        status.close()
        raise CodexStateInvalidError(
            f"the run status in {directory} cannot be written: {exc}", target_files=[str(directory)]
        ) from exc
    try:
        yield status
    finally:
        status.close()


def _read_status(path: Path) -> RunStatus | None:
    fd = _open_private(path, os.O_RDONLY | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as handle:
        info = os.fstat(handle.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid():
            return None
        data = handle.read(_STATUS_LIMIT + 1)
    if len(data) > _STATUS_LIMIT:
        return None
    try:
        return RunStatus.from_dict(json.loads(data))
    except (ValueError, RecursionError):
        return None


def _held(lock: IO[bytes] | int) -> bool:
    try:
        fcntl.flock(lock, fcntl.LOCK_SH | fcntl.LOCK_NB)
    except BlockingIOError:
        return True
    return False


def live_runs(directory: Path, workspace: Path | None = None) -> list[RunStatus]:
    """The live runs recorded in ``directory`` (only ``workspace``'s when given), oldest first.

    A status file whose lock no live process holds is stale: it is skipped and removed with its lock.
    """
    runs: list[RunStatus] = []
    if not directory.is_dir():
        return runs
    wanted = str(workspace) if workspace is not None else None
    for status_path in sorted(directory.glob(f"{_RUN_PREFIX}*.json")):
        run_id = status_path.name.removeprefix(_RUN_PREFIX).removesuffix(".json")
        lock_path = directory / f"{_RUN_PREFIX}{run_id}.lock"
        try:
            lock = _open_private(lock_path, os.O_RDONLY)
        except FileNotFoundError:
            with contextlib.suppress(OSError):
                status_path.unlink()
            continue
        except OSError:
            continue
        try:
            if not _held(lock):
                for stale in (status_path, directory / f".{_RUN_PREFIX}{run_id}.tmp", lock_path):
                    with contextlib.suppress(OSError):
                        stale.unlink()
                continue
            with contextlib.suppress(OSError):
                record = _read_status(status_path)
                if record is not None and (wanted is None or record.workspace == wanted):
                    runs.append(record)
        finally:
            os.close(lock)
    return sorted(runs, key=lambda run: (run.started_at, run.pid))


def now() -> str:
    """The current UTC time as status records write it."""
    return _now()
