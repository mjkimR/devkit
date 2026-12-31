"""Private assignment files shared by all checkouts of a Git repository."""

from __future__ import annotations

import hashlib
import json
import os
import stat
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from devkit.advisory import Actor, Retry
from devkit_core.base.errors import DevkitCoreError, GitError, LockHeldError, UnsafePathError
from devkit_core.core.files import atomic_write_text
from devkit_core.core.git import run_git_text
from devkit_core.core.locks import file_lock

from devkit_dist.features.project.models.strict_json import strict_json_loads
from devkit_dist.features.project.models.working_context import ContextStaleError, ContextUnverifiedError


class ContextUnavailableError(DevkitCoreError):
    code = "CONTEXT_UNAVAILABLE"
    actor = Actor.DEVELOPER
    retry = Retry.AFTER_FIX
    fix = "Recover the current brief from the Host and verify the private store before using notes again."


def _common_directory(root: Path, project: str) -> Path:
    try:
        top = run_git_text(root, "rev-parse", "--show-toplevel", isolated_env=True)
        common = run_git_text(root, "rev-parse", "--path-format=absolute", "--git-common-dir", isolated_env=True)
        if root == Path(top).resolve(strict=True) and project == common == str(Path(common).resolve(strict=True)):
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


class ContextStore:
    """A single slot. The use case checks binding and version inside locked() before any mutation."""

    def __init__(self, root: Path, project: str, task_id: str, assignment: str) -> None:
        self._directory = _common_directory(root, project) / "devkit-context"
        key = json.dumps([project, task_id, assignment], separators=(",", ":")).encode("ascii")
        digest = hashlib.sha256(key).hexdigest()
        self._note = self._directory / f"{digest}.json"
        self._lock = self._directory / f"{digest}.lock"
        self._creating: bool | None = None

    def read(self) -> dict[str, object] | None:
        """Read one complete old or new file without creating a directory or lock."""
        try:
            if not _private(self._directory, directory=True):
                return None
            _private(self._lock)
            if not _private(self._note):
                return None
            try:
                raw = self._note.read_text(encoding="utf-8")
            except FileNotFoundError:  # Concurrent retirement.
                return None
            record = strict_json_loads(raw, reject_constants=True)
        except OSError:
            raise ContextUnavailableError("Cannot read the working context.") from None
        except (ValueError, RecursionError):
            raise ContextUnavailableError("Invalid working context JSON.") from None
        if not isinstance(record, dict):
            raise ContextUnavailableError("Expected a working context object.")
        return record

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
