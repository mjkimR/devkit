"""The opt-in raw event log of a Codex run (``--save-log``)."""

from __future__ import annotations

import os
import stat
from pathlib import Path
from typing import IO

from devkit.advisory import ArgumentError


def open_raw_log(path: Path) -> tuple[Path, IO[bytes]]:
    """``path`` (its parent resolved) opened for the raw event stream, owner-only (``0600``) even when it existed.

    The final component is never followed: a symbolic link or any other non-regular file there is refused before it
    is truncated.
    """
    expanded = path.expanduser()
    fix = "Pass a path to a new or regular file to --save-log"
    try:
        parent = expanded.parent.resolve()
        parent.mkdir(parents=True, exist_ok=True)
        resolved = parent / expanded.name
        fd = os.open(resolved, os.O_WRONLY | os.O_CREAT | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
    except OSError as exc:
        raise ArgumentError(
            f"--save-log {path}: cannot be written: {exc}", target_files=["--save-log"], fix=fix
        ) from exc
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise ArgumentError(f"--save-log {path}: not a regular file", target_files=["--save-log"], fix=fix)
        os.ftruncate(fd, 0)
        os.fchmod(fd, 0o600)
        os.set_blocking(fd, True)
    except OSError as exc:
        os.close(fd)
        raise ArgumentError(
            f"--save-log {path}: cannot be written: {exc}", target_files=["--save-log"], fix=fix
        ) from exc
    except ArgumentError:
        os.close(fd)
        raise
    return resolved, os.fdopen(fd, "wb")
