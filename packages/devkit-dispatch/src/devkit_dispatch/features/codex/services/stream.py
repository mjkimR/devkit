"""Filtering the ``codex exec --json`` event stream down to what a caller needs, and classifying a failed run.

Only the session ID (``thread.started``), the last agent message, the run's error events (top-level ``error`` and
``turn.failed``, each line cut to 2000 characters, the last 20 kept) and a count of every event type are kept;
command output and intermediate messages are dropped as they stream by. An item that completed as ``failed`` (a
command that exited non-zero) is part of the run's work, never a run failure. A line that is not a JSON object is
counted as invalid and fails the run (``CODEX_FAILED``); an event of an unknown type is counted and ignored.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Any

from devkit.advisory import AdvisoryError

from devkit_dispatch.features.codex.models.errors import (
    CodexAuthError,
    CodexFailedError,
    CodexQuotaError,
    CodexTimeoutError,
)
from devkit_dispatch.features.codex.models.status import event_kind

# Codex's own failure wording; a bare status number is not matched, so incidental text rarely misclassifies a run.
QUOTA = re.compile(
    r"quota exceeded|exceeded (?:your|the) (?:current )?quota|rate.?limit(?:ed| exceeded| reached)|usage.?limit"
    r"|too many requests",
    re.IGNORECASE,
)
AUTH = re.compile(
    r"unauthenticated|401 unauthorized|not logged in|login required|authentication (?:failed|required)",
    re.IGNORECASE,
)
FAILURE_EVENTS = frozenset({"error", "turn.failed"})
_DETAIL_LIMIT = 5
_LINE_LIMIT = 2000
_ERROR_EVENT_LIMIT = 20


@dataclass(frozen=True)
class Event:
    """One parsed event: its ``type`` (empty when absent) and its ``item`` object, if any."""

    type: str
    item: dict[str, Any] | None


@dataclass
class StreamFilter:
    """Accumulates one run's events; ``feed`` takes each raw line Codex wrote on standard output."""

    session_id: str | None = None
    final_message: str = ""
    error_events: list[str] = field(default_factory=list)
    event_counts: dict[str, int] = field(default_factory=dict)
    invalid_lines: int = 0
    first_invalid: str | None = None

    def feed(self, raw_line: str) -> Event | None:
        """Parse one line; the event, or ``None`` for a blank or invalid line."""
        line = raw_line.strip()
        if not line:
            return None
        try:
            event = json.loads(line)
        except (ValueError, RecursionError):
            event = None
        if not isinstance(event, dict):
            self.invalid_lines += 1
            if self.first_invalid is None:
                self.first_invalid = line[:_LINE_LIMIT]
            return None
        raw_type = event.get("type")
        event_type = raw_type if isinstance(raw_type, str) else ""
        kind = event_kind(event_type)
        self.event_counts[kind] = self.event_counts.get(kind, 0) + 1
        item = event.get("item") if isinstance(event.get("item"), dict) else None
        if event_type == "thread.started":
            thread_id = event.get("thread_id")
            if isinstance(thread_id, str) and thread_id:
                self.session_id = thread_id
        elif event_type == "item.completed" and item is not None:
            if item.get("type") == "agent_message" and isinstance(item.get("text"), str):
                self.final_message = item["text"]
        elif event_type in FAILURE_EVENTS:
            self.error_events.append(line[:_LINE_LIMIT])
            del self.error_events[:-_ERROR_EVENT_LIMIT]
        return Event(event_type, item)


def classify_failure(
    stream: StreamFilter, *, exit_code: int, timed_out: bool, stderr: tuple[str, ...]
) -> AdvisoryError | None:
    """The advisory a finished run ends with, or ``None`` when it succeeded.

    A timeout is ``CODEX_TIMEOUT``; otherwise Codex's quota or rate-limit wording in the error events or standard
    error is ``CODEX_QUOTA``, its authentication wording ``CODEX_AUTH``, and any other non-zero exit, error event or
    invalid event line ``CODEX_FAILED``. The details keep the last error events (else the last standard error lines).
    """
    if not (timed_out or exit_code != 0 or stream.error_events or stream.invalid_lines):
        return None
    session = stream.session_id or "none"
    details = list(stream.error_events[-_DETAIL_LIMIT:] or stderr[-_DETAIL_LIMIT:])
    if timed_out:
        return CodexTimeoutError(f"Codex timed out and was stopped (session_id={session})", *stderr[-_DETAIL_LIMIT:])
    combined = "\n".join([*stream.error_events, *stderr])
    if QUOTA.search(combined):
        return CodexQuotaError(f"Codex reported a quota or rate limit (session_id={session})", *details)
    if AUTH.search(combined):
        return CodexAuthError(f"Codex reported an authentication failure (session_id={session})", *details)
    if stream.invalid_lines:
        return CodexFailedError(
            f"Codex wrote {stream.invalid_lines} event line(s) that are not JSON objects (session_id={session})",
            f"First invalid line: {stream.first_invalid}",
            *details,
        )
    return CodexFailedError(
        f"Codex failed (exit_code={exit_code}, error_events={len(stream.error_events)}, session_id={session})",
        *details,
    )
