"""The status record of one live Codex run: structure only, never prompt, command, output or message text."""

from __future__ import annotations

import re
from dataclasses import dataclass, field, replace
from typing import Any

from devkit_dispatch.features.codex.models.run import ALLOWED_SANDBOXES

# Event types counted by name; any other type is counted as ``other`` (newer Codex events never fail a run).
EVENT_TYPES = frozenset(
    {
        "thread.started",
        "turn.started",
        "turn.completed",
        "turn.failed",
        "item.started",
        "item.updated",
        "item.completed",
        "error",
    }
)
ITEM_TYPES = frozenset(
    {
        "agent_message",
        "reasoning",
        "command_execution",
        "file_change",
        "mcp_tool_call",
        "dynamic_tool_call",
        "collab_tool_call",
        "web_search",
        "todo_list",
        "error",
    }
)
OTHER = "other"
# The events whose arrival is written to the status file; the others are only counted until the next one.
MILESTONES = frozenset(EVENT_TYPES - {"item.updated"})
_OUTCOME = re.compile(r"(exit -?[0-9]{1,3}|[0-9]{1,6} changes|pending|in_progress|completed|failed)")
_ID_LIMIT = 256


def event_kind(value: object) -> str:
    """``value`` when it is a counted event type, else ``other``."""
    return value if isinstance(value, str) and value in EVENT_TYPES else OTHER


def item_kind(value: object) -> str:
    """``value`` when it is a known item type, else ``other``."""
    return value if isinstance(value, str) and value in ITEM_TYPES else OTHER


def item_outcome(item: dict[str, Any]) -> str | None:
    """A short structural outcome of an item: ``exit <n>``, ``<n> changes`` or its status; never its text."""
    exit_code = item.get("exit_code")
    if type(exit_code) is int and -255 <= exit_code <= 255:
        return f"exit {exit_code}"
    changes = item.get("changes")
    if isinstance(changes, list):
        return f"{len(changes)} changes"
    status = item.get("status")
    if isinstance(status, str) and status in ("pending", "in_progress", "completed", "failed"):
        return status
    return None


@dataclass(frozen=True)
class RunStatus:
    """One live run as ``devkit codex status`` lists it; times are UTC ISO 8601 seconds."""

    pid: int
    workspace: str
    sandbox: str
    model: str
    effort: str
    session_id: str | None
    started_at: str
    updated_at: str
    event_counts: dict[str, int] = field(default_factory=dict)
    last_event: str | None = None
    last_item: str | None = None
    last_item_outcome: str | None = None

    def observed(self, event_type: str, item: dict[str, Any] | None, session_id: str | None, now: str) -> RunStatus:
        """This record after one event: its type counted, the last item's type and outcome, the session ID."""
        kind = event_kind(event_type)
        counts = dict(self.event_counts)
        counts[kind] = counts.get(kind, 0) + 1
        last_item, outcome = self.last_item, self.last_item_outcome
        if item is not None and kind in ("item.started", "item.updated", "item.completed"):
            last_item, outcome = item_kind(item.get("type")), item_outcome(item)
        return replace(
            self,
            session_id=session_id[:_ID_LIMIT] if session_id else self.session_id,
            updated_at=now,
            event_counts=counts,
            last_event=kind,
            last_item=last_item,
            last_item_outcome=outcome,
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "pid": self.pid,
            "workspace": self.workspace,
            "sandbox": self.sandbox,
            "model": self.model,
            "effort": self.effort,
            "session_id": self.session_id,
            "started_at": self.started_at,
            "updated_at": self.updated_at,
            "event_counts": dict(sorted(self.event_counts.items())),
            "last_event": self.last_event,
            "last_item": self.last_item,
            "last_item_outcome": self.last_item_outcome,
        }

    @classmethod
    def from_dict(cls, data: object) -> RunStatus | None:
        """The record ``data`` holds, or ``None`` when its shape is not a status record's."""
        if not isinstance(data, dict):
            return None
        pid = data.get("pid")
        if type(pid) is not int or not 0 < pid <= 2**31 - 1:
            return None
        texts = ("workspace", "model", "effort", "started_at", "updated_at")
        if not all(isinstance(data.get(key), str) for key in texts) or data.get("sandbox") not in ALLOWED_SANDBOXES:
            return None
        optional = ("session_id", "last_event", "last_item", "last_item_outcome")
        if not all(data.get(key) is None or isinstance(data.get(key), str) for key in optional):
            return None
        counts = data.get("event_counts", {})
        if not isinstance(counts, dict) or not all(
            isinstance(key, str) and type(value) is int and value >= 0 for key, value in counts.items()
        ):
            return None
        outcome = data.get("last_item_outcome")
        if outcome is not None and not _OUTCOME.fullmatch(outcome):
            return None
        return cls(
            pid=pid,
            workspace=data["workspace"],
            sandbox=data["sandbox"],
            model=data["model"],
            effort=data["effort"],
            session_id=data.get("session_id"),
            started_at=data["started_at"],
            updated_at=data["updated_at"],
            event_counts={key: counts[key] for key in counts},
            last_event=data.get("last_event"),
            last_item=data.get("last_item"),
            last_item_outcome=outcome,
        )
