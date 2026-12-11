"""The event stream filter and failure classification (AC-01, AC-12)."""

from __future__ import annotations

import json

import pytest
from devkit_dispatch.features.codex.services.stream import StreamFilter, classify_failure


def _feed(stream: StreamFilter, *events: object) -> None:
    for event in events:
        stream.feed(event if isinstance(event, str) else json.dumps(event))


def test_the_filter_keeps_the_session_the_last_message_and_error_events() -> None:
    stream = StreamFilter()
    _feed(
        stream,
        {"type": "thread.started", "thread_id": "thr-123"},
        {"type": "item.completed", "item": {"type": "command_execution", "aggregated_output": "x" * 50000}},
        {"type": "item.completed", "item": {"type": "agent_message", "text": "interim"}},
        {"type": "item.completed", "item": {"type": "agent_message", "text": "final answer"}},
        {"type": "turn.failed", "error": {"message": "boom"}},
        "",
    )
    assert (stream.session_id, stream.final_message) == ("thr-123", "final answer")
    assert len(stream.error_events) == 1 and "boom" in stream.error_events[0]
    assert stream.invalid_lines == 0


def test_failed_items_are_work_and_only_run_failure_events_are_kept() -> None:
    stream = StreamFilter()
    failed = {"type": "command_execution", "command": "rg x", "aggregated_output": "401 Unauthorized quota 429"}
    _feed(
        stream,
        {"type": "thread.started", "thread_id": "thr-1"},
        {"type": "item.completed", "item": {**failed, "exit_code": 1, "status": "failed"}},
        {"type": "item.completed", "item": {"type": "error", "message": "x"}},
        {"type": "item.completed", "item": {"type": "agent_message", "text": "All done."}},
        {"type": "turn.completed"},
    )
    assert stream.error_events == []
    assert classify_failure(stream, exit_code=0, timed_out=False, stderr=()) is None
    _feed(stream, {"type": "error", "message": "stream disconnected"})
    assert len(stream.error_events) == 1


def test_kept_error_events_are_bounded() -> None:
    stream = StreamFilter()
    _feed(stream, *({"type": "error", "message": f"{index} " + "x" * 5000} for index in range(30)))
    assert len(stream.error_events) == 20 and stream.error_events[0].startswith('{"type": "error", "message": "10 ')
    assert all(len(line) <= 2000 for line in stream.error_events)


@pytest.mark.parametrize("text", ["test_quota_429.py failed at line 401", "unauthorized_access_test failed"])
def test_incidental_numbers_and_words_are_not_quota_or_auth(text: str) -> None:
    error = classify_failure(StreamFilter(), exit_code=1, timed_out=False, stderr=(text,))
    assert error is not None and error.code == "CODEX_FAILED"


def test_unknown_event_types_are_counted_and_ignored() -> None:
    stream = StreamFilter()
    _feed(stream, {"type": "brand.new"}, {"type": "brand.newer"}, {"no": "type"}, {"type": "turn.started"})
    assert stream.event_counts == {"other": 3, "turn.started": 1}
    assert stream.error_events == [] and stream.invalid_lines == 0
    assert classify_failure(stream, exit_code=0, timed_out=False, stderr=()) is None


@pytest.mark.parametrize("line", ["not-json", "[1, 2]", '"text"', "42", "null", "{"])
def test_a_line_that_is_not_a_json_object_fails_the_run(line: str) -> None:
    stream = StreamFilter()
    _feed(stream, {"type": "thread.started", "thread_id": "thr-1"}, line)
    assert stream.invalid_lines == 1
    error = classify_failure(stream, exit_code=0, timed_out=False, stderr=())
    assert error is not None and error.code == "CODEX_FAILED"
    assert "thr-1" in error.message and any(line in detail for detail in error.details)


@pytest.mark.parametrize(
    ("exit_code", "timed_out", "stderr", "events", "code"),
    [
        (124, True, ("Error: 429",), [], "CODEX_TIMEOUT"),
        (1, False, ("Error: 429 rate limit exceeded",), [], "CODEX_QUOTA"),
        (0, False, (), [{"type": "error", "message": "usage limit reached"}], "CODEX_QUOTA"),
        (1, False, ("Error: 401 Unauthorized",), [], "CODEX_AUTH"),
        (1, False, ("authentication failed",), [], "CODEX_AUTH"),
        (3, False, ("boom",), [], "CODEX_FAILED"),
        (0, False, (), [{"type": "turn.failed", "error": {"message": "denied"}}], "CODEX_FAILED"),
    ],
)
def test_failures_are_classified(
    exit_code: int, timed_out: bool, stderr: tuple[str, ...], events: list[dict], code: str
) -> None:
    stream = StreamFilter()
    _feed(stream, {"type": "thread.started", "thread_id": "thr-9"}, *events)
    error = classify_failure(stream, exit_code=exit_code, timed_out=timed_out, stderr=stderr)
    assert error is not None and error.code == code
    assert "thr-9" in error.message
    assert error.fix is None or "devkit" not in error.fix
    assert int(error.exit_code) == 1


def test_a_clean_run_has_no_error() -> None:
    assert classify_failure(StreamFilter(), exit_code=0, timed_out=False, stderr=("warning: x",)) is None
