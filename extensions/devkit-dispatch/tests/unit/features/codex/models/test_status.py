"""The status record keeps structure only (AC-09)."""

from __future__ import annotations

import json

from devkit_dispatch.features.codex.models.status import RunStatus


def _record() -> RunStatus:
    return RunStatus(
        pid=4242,
        workspace="/w",
        sandbox="read-only",
        model="gpt-6-luna",
        effort="high",
        session_id=None,
        started_at="2026-12-11T00:00:00Z",
        updated_at="2026-12-11T00:00:00Z",
    )


def test_observing_events_keeps_counts_types_and_outcomes_never_text() -> None:
    record = _record()
    command = {"type": "command_execution", "command": "cat secret.txt", "aggregated_output": "private"}
    record = record.observed("thread.started", None, "thr-1", "t1")
    record = record.observed("item.started", command, "thr-1", "t2")
    record = record.observed("item.completed", {**command, "exit_code": 0}, "thr-1", "t3")
    record = record.observed("item.completed", {"type": "agent_message", "text": "my secret message"}, "thr-1", "t4")
    record = record.observed("brand.new", {"type": "agent_message", "text": "x"}, "thr-1", "t5")
    assert record.session_id == "thr-1" and record.updated_at == "t5"
    assert record.event_counts == {"thread.started": 1, "item.started": 1, "item.completed": 2, "other": 1}
    assert (record.last_event, record.last_item, record.last_item_outcome) == ("other", "agent_message", None)
    text = json.dumps(record.to_dict())
    for secret in ("cat secret.txt", "private", "my secret message"):
        assert secret not in text


def test_item_outcomes_are_structural() -> None:
    record = _record()
    assert (
        record.observed("item.completed", {"type": "command_execution", "exit_code": 2}, None, "t").last_item_outcome
        == "exit 2"
    )
    assert (
        record.observed("item.completed", {"type": "file_change", "changes": [1, 2]}, None, "t").last_item_outcome
        == "2 changes"
    )
    assert record.observed("item.started", {"type": "mystery", "status": "in_progress"}, None, "t").last_item == "other"


def test_a_record_round_trips_and_a_malformed_one_is_refused() -> None:
    record = _record().observed("turn.started", None, "thr-1", "t1")
    assert RunStatus.from_dict(json.loads(json.dumps(record.to_dict()))) == record
    data = record.to_dict()
    for broken in (
        {**data, "pid": 0},
        {**data, "pid": "1"},
        {**data, "sandbox": "danger-full-access"},
        {**data, "event_counts": {"x": -1}},
        {**data, "last_item_outcome": "printed the secret"},
        {**data, "workspace": None},
        [],
    ):
        assert RunStatus.from_dict(broken) is None
