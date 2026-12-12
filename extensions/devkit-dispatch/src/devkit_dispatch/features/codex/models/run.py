"""The request and result of one ``devkit codex run`` or ``resume``."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from devkit.advisory import AdvisoryError

ALLOWED_SANDBOXES = ("workspace-write", "read-only")
# The exit status reported for a run stopped by --timeout, as timeout(1) reports it.
TIMEOUT_EXIT_CODE = 124


@dataclass(frozen=True)
class RunRequest:
    """One Codex session to start (``session_id`` is ``None``) or resume.

    ``workdir`` and ``add_dirs`` are taken as given; the use case resolves and checks them. ``timeout`` is the
    duration text of ``--timeout`` (``600s``, ``30m``, ``1h``, or bare seconds).
    """

    prompt: str
    workdir: str | Path
    sandbox: str
    model: str
    effort: str
    session_id: str | None = None
    worktree: bool = False
    timeout: str | None = None
    save_log: Path | None = None
    add_dirs: tuple[str, ...] = ()


@dataclass(frozen=True)
class RunResult:
    """What one Codex session reported, filtered: never a command, tool output or intermediate message.

    ``workspace_fingerprint`` is ``None`` only when the end-of-run fingerprint could not be read (``error`` is then
    ``CODEX_GIT_FAILED`` unless the run itself failed). ``error`` is the advisory the run ends with, or ``None`` when
    it succeeded; ``stderr`` keeps the last lines Codex wrote on its standard error, reported only on failure.
    """

    session_id: str | None
    exit_code: int
    sandbox: str
    model: str
    effort: str
    workspace: Path
    workspace_fingerprint: str | None
    final_message: str
    error_events: tuple[str, ...] = ()
    stderr: tuple[str, ...] = ()
    timed_out: bool = False
    saved_log: Path | None = None
    error: AdvisoryError | None = field(default=None, compare=False)

    def to_dict(self) -> dict[str, Any]:
        return {
            "session_id": self.session_id,
            "exit_code": self.exit_code,
            "sandbox": self.sandbox,
            "model": self.model,
            "effort": self.effort,
            "workspace": str(self.workspace),
            "workspace_fingerprint": self.workspace_fingerprint,
            "timed_out": self.timed_out,
            "saved_log": str(self.saved_log) if self.saved_log is not None else None,
            "error_events": list(self.error_events),
            "stderr": list(self.stderr) if self.error is not None else [],
            "final_message": self.final_message,
            "errors": [self.error.to_dict()] if self.error is not None else [],
        }
