"""Private assignment files shared by all checkouts of a Git repository."""

from __future__ import annotations

import hashlib
import json
import os
import stat
from collections.abc import Callable, Iterator
from contextlib import contextmanager, suppress
from pathlib import Path

from devkit.advisory import Actor, Retry
from devkit_core.base.errors import DevkitCoreError, GitError, LockHeldError, UnsafePathError
from devkit_core.core.files import atomic_write_text
from devkit_core.core.git import run_git_text
from devkit_core.core.locks import file_lock, flock_fd

from devkit_dist.features.project.models.strict_json import strict_json_loads
from devkit_dist.features.project.models.working_context import ContextStaleError, ContextUnverifiedError

_Validator = Callable[[dict[str, object]], None]


class ContextUnavailableError(DevkitCoreError):
    code = "CONTEXT_UNAVAILABLE"
    actor = Actor.DEVELOPER
    retry = Retry.AFTER_FIX
    fix = "Recover the current brief from the Host and verify the private store before using notes again."


def checkout_root(start: Path) -> Path:
    try:
        top = run_git_text(start, "rev-parse", "--show-toplevel", isolated_env=True)
        return Path(top).resolve(strict=True)
    except (GitError, OSError):
        raise ContextUnverifiedError("Cannot verify the Git checkout.") from None


def _common_directory(root: Path, project: str | None) -> Path:
    try:
        top = checkout_root(root)
        common = run_git_text(root, "rev-parse", "--path-format=absolute", "--git-common-dir", isolated_env=True)
        if root == top and project in (None, common) and common == str(Path(common).resolve(strict=True)):
            directory = Path(common)
            # A .git pointer can put Git metadata in a trackable directory. A linked
            # checkout still shares that directory with the original worktree.
            for parent in (directory, *directory.parents):
                if parent.name == ".git":
                    break
                if parent == root or (parent / ".git").exists():
                    raise UnsafePathError(
                        "Working notes would be inside a worktree.",
                        fix="Use the verified brief alone. Keep private Git storage outside trackable paths.",
                    )
            return directory
    except (GitError, OSError):
        raise ContextUnverifiedError("Cannot verify the Git checkout and project.") from None
    raise ContextUnverifiedError("The checkout or project does not match Git.")


def _private(path: Path, *, directory: bool = False) -> bool:
    """Return False only for absence. Never follow a link or repair permissions."""
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    safe = stat.S_ISDIR(info.st_mode) if directory else stat.S_ISREG(info.st_mode) and info.st_nlink == 1
    if not safe:
        raise UnsafePathError(
            "Unsafe working context path.",
            fix="Use the confirmed brief and check the store for links or unexpected file types.",
        )
    if info.st_uid != os.geteuid() or stat.S_IMODE(info.st_mode) != (0o700 if directory else 0o600):
        raise ContextUnavailableError("Working context ownership or permissions are not private.")
    return True


def _digest(*parts: str) -> str:
    key = json.dumps(parts, separators=(",", ":")).encode("ascii")
    return hashlib.sha256(key).hexdigest()


class ContextStore:
    """A single slot. The use case checks binding and version inside locked() before any mutation."""

    def __init__(self, root: Path, project: str | None = None, task_id: str = "", assignment: str = "") -> None:
        self._directory = _common_directory(root, project) / "devkit-context"
        self.project = str(self._directory.parent)
        self._worktree = str(root)
        digest = _digest(self.project, task_id, assignment)
        self._note = self._directory / f"{digest}.json"
        self._lock = self._directory / f"{digest}.lock"
        self._creating: bool | None = None

    @contextmanager
    def membership(self, *, create: bool = False, shared: bool = False) -> Iterator[None]:
        """Stabilize membership and holds before taking a slot lock. A read creates nothing."""
        try:
            if not _private(self._directory, directory=True):
                if shared:
                    # A first bind and hold could otherwise land between held() and the record read.
                    raise ContextUnverifiedError("No working context bindings are available.")
                if not create:
                    raise ContextStaleError("The working context no longer exists.")
                self._directory.mkdir(mode=0o700, exist_ok=True)
                _private(self._directory, directory=True)
            fd = os.open(self._directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
            try:
                flock_fd(fd, target=self._directory, shared=shared, timeout=10, what="waiting for context bindings")
                yield
            finally:
                os.close(fd)
        except OSError:
            raise ContextUnavailableError("Cannot access private working context bindings.") from None

    def _hold(self, caller: str) -> Path:
        return self._directory / f"{_digest(self._worktree, caller)}.hold"

    def held(self, caller: str) -> bool:
        return _private(self._directory, directory=True) and _private(self._hold(caller))

    def withhold(self, caller: str) -> None:
        self._require_mutation()
        if not self.held(caller):
            atomic_write_text(self._hold(caller), "", mode=0o600)

    def release(self, caller: str) -> None:
        # The caller checked this marker under the directory lock. The slot
        # change has committed. A failed unlink leaves the old ID blocked.
        with suppress(OSError):
            self._hold(caller).unlink()

    def records(self, *, validate: _Validator | None = None) -> Iterator[dict[str, object]]:
        """Check the file key before allowing a record to participate in lookup."""
        if not _private(self._directory, directory=True):
            return
        for path in self._directory.iterdir():
            if path.suffix != ".json":
                continue
            record = self._read(path, validate, discovery=True)
            if record is not None:
                yield record

    def read(self, *, validate: _Validator | None = None) -> dict[str, object] | None:
        """Read one complete old or new file without creating a directory or lock."""
        return self._read(self._note, validate, discovery=False)

    def _read(self, path: Path, validate: _Validator | None, *, discovery: bool) -> dict[str, object] | None:
        try:
            if not _private(self._directory, directory=True):
                return None
            has_lock = _private(path.with_suffix(".lock"))
            if not _private(path):
                return None
            try:
                raw = path.read_bytes()
            except FileNotFoundError:  # Concurrent retirement.
                return None
        except OSError:
            raise ContextUnavailableError("Cannot read the working context.") from None
        try:
            record = strict_json_loads(raw.decode("utf-8"), reject_constants=True)
            if not isinstance(record, dict):
                raise ValueError
            if discovery:
                task = record.get("task")
                assignment = record.get("assignment")
                task_id = task.get("task_id") if isinstance(task, dict) else None
                if (
                    record.get("project") != self.project
                    or not isinstance(task_id, str)
                    or not isinstance(assignment, str)
                    or path.stem != _digest(self.project, task_id, assignment)
                    or not has_lock
                ):
                    raise ValueError
            if validate is not None:
                validate(record)
            return record
        except (ValueError, RecursionError, ContextUnavailableError):
            # An authorized operator can match this offline without printing arbitrary directory entries.
            token = hashlib.sha256(os.fsencode(path.name)).hexdigest()[:16]
            raise ContextUnavailableError(f"Invalid working context record or lock (record id {token}).") from None

    @contextmanager
    def locked(self, *, create: bool = False) -> Iterator[None]:
        """Only a new binding creates the directory and lock. Keep the lock across retirement."""
        try:
            if create and not _private(self._directory, directory=True):
                self._directory.mkdir(mode=0o700, exist_ok=True)
            present = _private(self._directory, directory=True) and _private(self._note)
            if not present and not create:
                raise ContextStaleError("The working context no longer exists.")
            if not _private(self._lock) and present:
                raise ContextUnavailableError("Missing working context lock.")
            with file_lock(self._lock, timeout=10):
                if not _private(self._lock):
                    raise ContextUnavailableError("Missing working context lock.")
                self._creating = create
                try:
                    yield
                finally:
                    self._creating = None
        except LockHeldError as error:
            raise LockHeldError(
                "Another writer holds the working context lock.", seconds=error.seconds, what="waiting for the note"
            ) from None
        except OSError:
            raise ContextUnavailableError("Cannot access the private working context store.") from None

    def _require_mutation(self, *, allow_missing: bool = False) -> None:
        if self._creating is None or not _private(self._directory, directory=True) or not _private(self._lock):
            raise ContextUnavailableError("A working context mutation requires its private lock.")
        if not _private(self._note) and not (self._creating and allow_missing):
            raise ContextStaleError("The working context no longer exists.")

    def write(self, record: dict[str, object]) -> None:
        try:
            self._require_mutation(allow_missing=True)
            atomic_write_text(self._note, json.dumps(record, allow_nan=False) + "\n", mode=0o600)
        except (OSError, ValueError, RecursionError):
            raise ContextUnavailableError("Cannot save the working context.") from None

    def remove(self) -> None:
        try:
            self._require_mutation()
            self._note.unlink()
        except OSError:
            raise ContextUnavailableError("Cannot retire the working context.") from None
