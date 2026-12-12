"""Dispatch orchestration with no filesystem, runtime or provider dependencies."""

from __future__ import annotations

from collections.abc import Callable
from concurrent.futures import Future
from contextlib import nullcontext
from dataclasses import asdict, replace
from pathlib import Path
from threading import Barrier, Event
from time import monotonic
from typing import Any
from unittest.mock import Mock

import pytest
from devkit_dispatch.features.dispatch import usecases
from devkit_dispatch.features.dispatch.models import Failure, Job, Launch, Request
from devkit_dispatch.features.dispatch.usecases import Dispatch

_JOB = Job("@visual", "pi", "model", "new prompt", ("one", "two"), None)
_LAUNCH = Launch("/node", "/runtime", ["/pi-acp"], {"PATH": "/bin"})


@pytest.fixture
def repos(monkeypatch: pytest.MonkeyPatch) -> Mock:
    repos = Mock()
    monkeypatch.setattr(usecases.config, "Config", repos.config)
    monkeypatch.setattr(usecases.state, "Store", repos.store)
    monkeypatch.setattr(usecases.process, "execute", repos.execute)
    monkeypatch.setattr(usecases.artifacts, "Collector", repos.collector)
    repos.collector.return_value = nullcontext(repos.evidence)
    repos.config.return_value.jobs.return_value = [_JOB]
    repos.config.return_value.launch.return_value = _LAUNCH
    repos.session.id = "session"
    repos.session.backend = None
    repos.session.cwd = Path("/workspace")
    store = repos.store.return_value
    store.session.return_value = nullcontext(repos.session)
    store.run.return_value = nullcontext("run")
    store.directory.return_value = Path("/attempt")
    store.stopping.return_value = False
    return repos


def test_inspection_does_not_load_configuration(repos: Mock) -> None:
    store = repos.store.return_value
    dispatch = Dispatch()
    assert dispatch.execute(Request("status", recent=True)) is store.status.return_value
    store.status.assert_called_once_with(None, True)
    assert dispatch.execute(Request("stop", identity="attempt")) is store.stop.return_value
    store.stop.assert_called_once_with("attempt")
    repos.config.assert_not_called()
    repos.execute.assert_not_called()


@pytest.mark.parametrize("operation", ["root", "status", "save"])
def test_storage_errors_do_not_expose_diagnostics(repos: Mock, operation: str) -> None:
    failing = repos.store if operation == "root" else getattr(repos.store.return_value, operation)
    failing.side_effect = OSError("private path")
    repos.execute.side_effect = Failure("DISPATCH_SETUP")
    with pytest.raises(Failure, match=r"^DISPATCH_SETUP$"):
        Dispatch().execute(Request("status" if operation == "status" else "run"))


def test_resume_binds_before_launch_and_submits_before_answer(repos: Mock) -> None:
    request = Request("resume", identity="session", timeout=7)
    repos.session.previous = replace(_JOB, prompt="", images=())
    repos.session.backend = "backend"
    snapshots = []
    repos.store.return_value.save.side_effect = lambda result: snapshots.append(asdict(result))
    start = monotonic()

    def respond(*args: Any) -> str:
        launch, cwd, output, payload, deadline, stopping, receive = args
        repos.session.bind.assert_called_once_with(_JOB, _LAUNCH)
        assert (launch, cwd, output) == (_LAUNCH, Path("/workspace"), Path("/attempt/output"))
        assert start + 7 <= deadline <= monotonic() + 7
        assert not stopping()
        assert payload == {
            "runtime": "/runtime",
            "agent": "pi",
            "argv": ["/pi-acp"],
            "cwd": "/workspace",
            "attempt_id": repos.store.return_value.run.call_args.args[0][0].attempt_id,
            "backend": "backend",
            "model": "model",
            "prompt": "new prompt",
            "images": ["one", "two"],
            "timeout": 7,
        }
        receive({"type": "ready", "backend": "backend"})
        repos.session.submit.assert_called_once_with("backend")
        receive({"type": "text", "text": " first "})
        receive({"type": "text", "text": "second\n"})
        assert snapshots[-1]["partial"]
        repos.session.resolve.assert_not_called()
        receive({"type": "done", "stopReason": "end_turn"})
        return "end_turn"

    repos.execute.side_effect = respond
    report = Dispatch().execute(request)
    repos.config.return_value.jobs.assert_called_once_with(request, repos.session.previous)
    repos.session.resolve.assert_called_once_with()
    assert report == {"run_id": "run", "results": [snapshots[-1]]}
    assert snapshots[-1]["text"] == " first second\n"
    assert snapshots[-1]["state"] == "succeeded"
    assert not snapshots[-1]["partial"]


def test_changed_binding_refuses_before_run_but_load_failure_is_collected(repos: Mock) -> None:
    request = Request("resume", identity="session")
    repos.session.backend = "backend"
    repos.session.bind.side_effect = Failure("DISPATCH_SESSION")
    with pytest.raises(Failure, match="DISPATCH_SESSION"):
        Dispatch().execute(request)
    repos.store.return_value.run.assert_not_called()
    repos.execute.assert_not_called()

    repos.session.bind.side_effect = None
    repos.execute.side_effect = Failure("DISPATCH_SESSION")
    result = Dispatch().execute(request)["results"][0]
    assert (result["state"], result["code"]) == ("failed", "DISPATCH_SESSION")
    repos.session.submit.assert_not_called()
    repos.session.resolve.assert_not_called()


def test_overlap_and_order_survive_setup_failure_and_partial_timeout(repos: Mock) -> None:
    settings = repos.config.return_value
    settings.jobs.return_value = [_JOB, replace(_JOB, agent="codex", target="codex"), _JOB]
    settings.launch.side_effect = [_LAUNCH, Failure("DISPATCH_SETUP"), _LAUNCH]
    repos.store.return_value.session.side_effect = [
        nullcontext(Mock(id=str(index), cwd=Path(f"/{index}"), backend=None)) for index in range(3)
    ]
    both = Barrier(2, timeout=3)

    def respond(*args: Any) -> str:
        _, cwd, _, payload, _, _, receive = args
        assert (payload["prompt"], payload["images"]) == ("new prompt", ["one", "two"])
        both.wait()
        receive({"type": "ready", "backend": "backend"})
        receive({"type": "text", "text": cwd.name})
        if cwd.name == "0":
            raise Failure("DISPATCH_TIMEOUT")
        receive({"type": "done", "stopReason": "end_turn"})
        return "end_turn"

    repos.execute.side_effect = respond
    results = Dispatch().execute(Request("compare", jobs=2))["results"]
    assert [result["session_id"] for result in results] == ["0", "1", "2"]
    assert len({result["attempt_id"] for result in results}) == 3
    assert [(item["index"], item["text"], item["code"], item["partial"]) for item in results] == [
        (0, "0", "DISPATCH_TIMEOUT", True),
        (1, "", "DISPATCH_SETUP", False),
        (2, "2", "DISPATCH_OK", False),
    ]


@pytest.mark.parametrize(
    ("text", "evidence", "expected", "reason", "code"),
    [
        ("  ", None, None, "end_turn", "DISPATCH_EMPTY"),
        ("answer", None, "image", "end_turn", "DISPATCH_MISSING"),
        ("answer", {"kind": "file", "reason": "empty"}, None, "end_turn", "DISPATCH_ARTIFACT"),
        ("", {"kind": "file", "size": 4}, "file", "end_turn", "DISPATCH_OK"),
        ("answer", {"kind": "file", "size": 4}, "image", "end_turn", "DISPATCH_MISSING"),
        ("answer", None, None, "max_tokens", "DISPATCH_TRANSPORT"),
        ("answer", None, None, "cancelled", "DISPATCH_STOPPED"),
    ],
)
def test_completion_requires_all_evidence(
    repos: Mock, text: str, evidence: dict[str, object] | None, expected: str | None, reason: str, code: str
) -> None:
    repos.config.return_value.jobs.return_value = [replace(_JOB, expect=expected)]
    repos.evidence.collect.return_value = evidence

    def respond(*args: Any) -> str:
        receive = args[-1]
        receive({"type": "ready", "backend": "backend"})
        receive({"type": "text", "text": text})
        if evidence:
            receive({"type": "artifact", "kind": "file", "data": "secret"})
        receive({"type": "done", "stopReason": reason})
        return reason

    repos.execute.side_effect = respond
    result = Dispatch().execute(Request("run"))["results"][0]
    assert result["code"] == code
    assert result["artifacts"] == ([evidence] if evidence else [])
    assert result["cancellation"] == ("confirmed" if reason == "cancelled" else "unknown")


@pytest.mark.parametrize("terminal", [True, False])
def test_failed_transport_keeps_text_and_resolves_only_a_received_terminal(repos: Mock, terminal: bool) -> None:
    def respond(*args: Any) -> str:
        receive = args[-1]
        receive({"type": "ready", "backend": "backend"})
        receive({"type": "text", "text": "partial"})
        if terminal:
            receive({"type": "done", "stopReason": "end_turn"})
        raise Failure("DISPATCH_TRANSPORT")

    repos.execute.side_effect = respond
    result = Dispatch().execute(Request("run"))["results"][0]
    assert result["code"] == "DISPATCH_TRANSPORT"
    assert result["partial"] and result["text"] == "partial"
    assert repos.session.resolve.called is terminal


def test_keyboard_interrupt_cancels_active_and_queued_attempts(repos: Mock, monkeypatch: pytest.MonkeyPatch) -> None:
    started = Event()
    interrupted = Event()
    monkeypatch.setattr(usecases, "Event", lambda: interrupted)
    repos.config.return_value.jobs.return_value = [_JOB, _JOB]

    def interrupt(*args: Any) -> None:
        assert started.wait(3)
        raise KeyboardInterrupt

    def respond(*args: Any) -> str:
        stopping: Callable[[], bool] = args[-2]
        receive = args[-1]
        receive({"type": "ready", "backend": "backend"})
        receive({"type": "text", "text": "partial"})
        started.set()
        assert interrupted.wait(3)
        assert stopping()
        receive({"type": "done", "stopReason": "cancelled"})
        raise Failure("DISPATCH_STOPPED")

    monkeypatch.setattr(Future, "result", interrupt)
    repos.execute.side_effect = respond
    active, queued = Dispatch().execute(Request("parallel", jobs=1))["results"]
    repos.execute.assert_called_once()
    assert active["code"] == queued["code"] == "DISPATCH_INTERRUPTED"
    assert active["partial"] and active["cancellation"] == "confirmed"
    assert not queued["partial"] and queued["cancellation"] == "unknown"
