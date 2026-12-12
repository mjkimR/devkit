"""Private dispatch snapshots and kernel-owned session and run locks."""

from __future__ import annotations

import fcntl
import json
import os
import re
import stat
import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import asdict, fields
from pathlib import Path
from typing import Any
from uuid import uuid4

from devkit_dispatch.features.dispatch.models import Failure, Job, Launch, Result


def _identity(value: object) -> str:
    if not isinstance(value, str) or not re.fullmatch("[0-9a-f]{32}", value):
        raise Failure("DISPATCH_UNKNOWN")
    return value


def _nonempty(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _private(path: Path) -> os.stat_result:
    info = path.lstat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) != 0o700:
        raise Failure("DISPATCH_SETUP")
    return info


def _write(path: Path, record: dict[str, Any]) -> None:
    """Publish a complete checkpoint with a same-directory rename."""
    with tempfile.NamedTemporaryFile(dir=path.parent, mode="w", encoding="utf-8", delete=False) as stream:
        temporary = Path(stream.name)
        try:
            json.dump(record, stream, ensure_ascii=False)
            stream.flush()
            os.fsync(stream.fileno())
            os.replace(temporary, path)
        except BaseException:
            temporary.unlink(missing_ok=True)
            raise


def _read(path: Path) -> dict[str, Any]:
    try:
        if not stat.S_ISREG(path.lstat().st_mode):
            raise Failure("DISPATCH_SETUP")
        record = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise Failure("DISPATCH_UNKNOWN") from None
    except (OSError, ValueError, RecursionError):
        raise Failure("DISPATCH_SETUP") from None
    if not isinstance(record, dict):
        raise Failure("DISPATCH_SETUP")
    return record


@contextmanager
def _owner(path: Path) -> Iterator[None]:
    with os.fdopen(os.open(path, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600), "r+b") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise Failure("DISPATCH_BUSY") from None
        yield


def _active(path: Path) -> bool:
    # Concurrent readers must not mistake one another for the exclusive owner.
    if not path.is_file():
        raise Failure("DISPATCH_SETUP")
    with path.open("rb") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_SH | fcntl.LOCK_NB)
        except BlockingIOError:
            return True
        return False


def _previous(binding: Any) -> Job:
    if not isinstance(binding, dict):
        raise Failure("DISPATCH_SESSION")
    job = binding.get("job")
    argv = binding.get("argv")
    if (
        not isinstance(job, dict)
        or set(job) != {"target", "agent", "model"}
        or not _nonempty(job["target"])
        or not _nonempty(job["agent"])
        or (job["model"] is not None and not _nonempty(job["model"]))
        or not isinstance(argv, list)
        or not argv
        or not all(_nonempty(arg) for arg in argv)
        or not all(_nonempty(binding.get(key)) for key in ("node", "runtime", "cwd"))
        or not all(type(binding.get(key)) is int for key in ("device", "inode"))
        or not all(key in binding and (binding[key] is None or _nonempty(binding[key])) for key in ("pi", "codex"))
    ):
        raise Failure("DISPATCH_SESSION")
    return Job(**job, prompt="", images=(), expect=None)


def _snapshot(directory: Path) -> dict[str, Any]:
    result = _read(directory / "result.json")
    if (
        result.keys() != {field.name for field in fields(Result)}
        or result["attempt_id"] != directory.name
        or result["state"] not in ("running", "succeeded", "failed", "stopped", "interrupted")
        or not isinstance(result["text"], str)
        or not isinstance(result["code"], str)
        or not isinstance(result["artifacts"], list)
        or not all(isinstance(item, dict) for item in result["artifacts"])
    ):
        raise Failure("DISPATCH_SETUP")
    _identity(result["session_id"])
    return result


class Session:
    """The caller keeps the session reservation until publishing its final result."""

    def __init__(self, directory: Path, fresh: bool) -> None:
        self.id = directory.name
        self.cwd = directory / "cwd"
        self._path = directory / "session.json"
        self._binding: dict[str, Any] = {}
        self.backend: str | None = None
        self.previous: Job | None = None
        self.attempt_id: str | None = None
        if fresh:
            self.cwd.mkdir(mode=0o700)
        else:
            if not self._path.exists():
                raise Failure("DISPATCH_SESSION")
            record = _read(self._path)
            if not _nonempty(record.get("backend")) or type(record.get("outstanding")) is not bool:
                raise Failure("DISPATCH_SESSION")
            _identity(record.get("attempt_id"))
            if record["outstanding"]:
                raise Failure("DISPATCH_BUSY")
            self.previous = _previous(record.get("binding"))
            self._binding = record["binding"]
            self.backend = record["backend"]

    def bind(self, job: Job, launch: Launch) -> None:
        try:
            info = _private(self.cwd)
        except (OSError, Failure):
            raise Failure("DISPATCH_SESSION") from None
        binding = {
            "job": {"target": job.target, "agent": job.agent, "model": job.model},
            "cwd": str(self.cwd),
            "device": info.st_dev,
            "inode": info.st_ino,
            "node": launch.node,
            "runtime": launch.runtime,
            "argv": launch.argv,
            "pi": launch.env.get("PI_ACP_PI_COMMAND"),
            "codex": launch.env.get("CODEX_PATH"),
        }
        if self._binding and self._binding != binding:
            raise Failure("DISPATCH_SESSION")
        self._binding = binding

    def submit(self, backend: str) -> None:
        if not _nonempty(backend) or not self._binding or self.backend not in (None, backend):
            raise Failure("DISPATCH_SESSION")
        self.backend = backend
        self._publish(outstanding=True)

    def resolve(self) -> None:
        if not self.backend:
            raise Failure("DISPATCH_SESSION")
        self._publish(outstanding=False)

    def _publish(self, *, outstanding: bool) -> None:
        _write(
            self._path,
            {
                "binding": self._binding,
                "backend": self.backend,
                "attempt_id": self.attempt_id,
                "outstanding": outstanding,
            },
        )


class Store:
    """A run manifest becomes visible only after all ordered attempts have snapshots."""

    def __init__(self) -> None:
        root = Path.home() / ".local/state/devkit/dispatch"
        if not root.is_absolute():
            raise Failure("DISPATCH_SETUP")
        root.mkdir(mode=0o700, parents=True, exist_ok=True)
        _private(root)
        self._runs = root / "runs"
        self._sessions = root / "sessions"
        self._attempts = root / "attempts"
        for directory in (self._runs, self._sessions, self._attempts):
            directory.mkdir(mode=0o700, exist_ok=True)
            _private(directory)
        self._reserved: dict[str, Session] = {}

    @contextmanager
    def session(self, identity: str | None) -> Iterator[Session]:
        directory = self._sessions / (uuid4().hex if identity is None else _identity(identity))
        if identity is None:
            directory.mkdir(mode=0o700)
        elif not directory.exists():
            raise Failure("DISPATCH_UNKNOWN")
        _private(directory)
        with _owner(directory / "owner.lock"):
            session = Session(directory, identity is None)
            self._reserved[session.id] = session
            try:
                yield session
            finally:
                del self._reserved[session.id]

    @contextmanager
    def run(self, results: list[Result]) -> Iterator[str]:
        run_id = uuid4().hex
        with _owner(self._runs / f"{run_id}.lock"):
            attempts = []
            for result in results:
                attempt = _identity(result.attempt_id)
                session = self._reserved.get(_identity(result.session_id))
                if session is None:
                    raise Failure("DISPATCH_SESSION")
                session.attempt_id = attempt
                directory = self._attempts / attempt
                directory.mkdir(mode=0o700)
                _write(directory / "owner.json", {"run_id": run_id})
                self.save(result)
                attempts.append(attempt)
            _write(self._runs / f"{run_id}.json", {"attempts": attempts})
            yield run_id

    def directory(self, attempt_id: str) -> Path:
        directory = self._attempts / _identity(attempt_id)
        if not directory.exists():
            raise Failure("DISPATCH_UNKNOWN")
        _private(directory)
        return directory

    def save(self, result: Result) -> None:
        session = self._reserved.get(_identity(result.session_id))
        if session is None or session.attempt_id != result.attempt_id:
            raise Failure("DISPATCH_SESSION")
        path = self.directory(result.attempt_id) / "result.json"
        result.path = str(path)
        _write(path, asdict(result))

    def stopping(self, attempt_id: str) -> bool:
        return (self.directory(attempt_id) / "stop").exists()

    def stop(self, identity: str) -> dict[str, str]:
        directory = self.directory(identity)
        run_id = _identity(_read(directory / "owner.json").get("run_id"))
        active = _active(self._runs / f"{run_id}.lock")
        state = _snapshot(directory)["state"]
        if state == "running" and active:
            (directory / "stop").touch(mode=0o600)
            state = "requested"
        elif state in {"interrupted", "running"}:
            state = "interrupted"
        else:
            state = "terminal"
        return {"attempt_id": identity, "state": state}

    def status(self, identity: str | None, recent: bool) -> dict[str, Any]:
        if identity is not None:
            return self._inspect(self._runs / f"{_identity(identity)}.json", summary=False)
        # Manifests are immutable, so completion and checkpointing never change their order.
        manifests = sorted(self._runs.glob("*.json"), key=lambda path: path.stat().st_mtime_ns, reverse=True)
        runs = []
        for manifest in manifests[:20] if recent else manifests:
            run = self._inspect(manifest, summary=True, active_only=not recent)
            if recent or run["results"]:
                runs.append(run)
        return {"runs": runs}

    def _inspect(self, manifest: Path, *, summary: bool, active_only: bool = False) -> dict[str, Any]:
        active = manifest.exists() and _active(manifest.with_suffix(".lock"))
        results = []
        if active_only and not active:
            return {"run_id": manifest.stem, "results": []}
        attempts = _read(manifest).get("attempts")
        if not isinstance(attempts, list) or not attempts:
            raise Failure("DISPATCH_SETUP")
        for attempt in attempts:
            result = _snapshot(self.directory(attempt))
            if result["state"] == "running" and not active:
                result.update(
                    state="interrupted",
                    code="DISPATCH_INTERRUPTED",
                    partial=bool(result["text"] or result["artifacts"]),
                )
            if active_only and result["state"] != "running":
                continue
            if summary:
                result = {key: result[key] for key in ("attempt_id", "session_id", "state")}
            results.append(result)
        return {"run_id": manifest.stem, "results": results}
