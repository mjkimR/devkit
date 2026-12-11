"""The opt-in raw event log of a Codex run (``--save-log``)."""

from __future__ import annotations

import os
from pathlib import Path
from typing import IO

from devkit.advisory import ArgumentError


def open_raw_log(path: Path) -> tuple[Path, IO[bytes]]:
    """``path`` resolved and opened for the raw event stream, owner-only (``0600``) even when it existed."""
    resolved = path.expanduser().resolve()
    try:
        resolved.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(resolved, os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_NOFOLLOW, 0o600)
        os.fchmod(fd, 0o600)
    except OSError as exc:
        raise ArgumentError(
            f"--save-log {path}: cannot be written: {exc}",
            target_files=["--save-log"],
            fix="Pass a writable file path to --save-log",
        ) from exc
    return resolved, os.fdopen(fd, "wb")
