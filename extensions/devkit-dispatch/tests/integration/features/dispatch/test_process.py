"""Exercise bridge supervision without requiring Node or acpx."""

from __future__ import annotations

import fcntl
import json
import sys
import time
from collections.abc import Callable
from pathlib import Path

import pytest
from devkit_dispatch.features.dispatch.models import Failure, Launch, Request
from devkit_dispatch.features.dispatch.repositories import process
from devkit_dispatch.features.dispatch.repositories.config import Config
from devkit_dispatch.features.dispatch.repositories.state import Session, Store
from devkit_dispatch.features.dispatch.usecases import Dispatch

_NODE = r"""
import json, os, sys, time
from pathlib import Path

mode = os.environ["MODE"]
if sys.argv[1] == "--version":
    assert "DISPATCH_OUTPUT_DIR" not in os.environ
    if mode == "probe":
        time.sleep(30)
    print(os.environ["VERSION"])
    sys.exit()

if mode == "workflow":
    req = json.loads(input())
    def emit(**event):
        print(json.dumps(event), flush=True)
    emit(type="ready", backend=req["backend"] or "initial")
    assert json.loads(input()) == {"type": "go"}
    with Path("sent").open("a") as log:
        print(req["prompt"], file=log)
    emit(type="text", text=req["prompt"])
    if req["prompt"] == "malformed":
        emit(type="text", text=chr(0xd800))
    emit(type="done", stopReason="end_turn")
    sys.exit()
assert Path(sys.argv[1]).name == "bridge.mjs"
assert Path(os.environ["DISPATCH_OUTPUT_DIR"]) == Path.cwd() / "out"
assert "UNTRUSTED" not in os.environ
print("private diagnostics", file=sys.stderr)
Path("started").touch()
if mode == "write":
    time.sleep(30)

def send(event, **fields):
    print(json.dumps(dict(type=event, **fields)), flush=True)

request = json.loads(input())
if mode == "malformed":
    print("private diagnostics")
    sys.exit(1)
if mode == "model":
    send("error", code="DISPATCH_MODEL")
    sys.exit(1)
if mode == "unknown":
    send("error", code="DISPATCH_private")
    sys.exit(1)
if mode == "read":
    print('{"type":', end="", flush=True)
    time.sleep(30)
send("ready", backend="known")
assert json.loads(input()) == {"type": "go"}
Path("submitted").touch()
assert Path("checkpoint").exists()
send("text", text=request["prompt"])
if mode == "finished":
    os.close(0)
    send("done", stopReason="cancelled")
elif mode == "cancel":
    assert json.loads(input()) == {"type": "cancel"}
    send("done", stopReason="cancelled")
elif mode == "group":
    import fcntl
    with open("lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if os.fork() == 0:
            time.sleep(30)
        Path("locked").touch()
        time.sleep(30)
elif mode != "no-done":
    send("artifact", kind="file", path="report")
    send("done", stopReason="end_turn")
    if mode == "failed":
        sys.exit(1)
    if mode == "shutdown":
        sys.stdout.flush()
        os.close(1)
        time.sleep(30)
"""


class _Attempt:
    def __init__(self, directory: Path) -> None:
        node = directory / "fake node"
        node.write_text(f"#!{sys.executable}\n{_NODE}")
        node.chmod(0o700)
        self.launch = Launch(str(node), "runtime", [], {"VERSION": "v22.13.0"})
        self.directory = directory
        self.events: list[dict[str, object]] = []

    def receive(self, event: dict[str, object]) -> None:
        if event["type"] == "ready":
            (self.directory / "checkpoint").touch()
        self.events.append(event)

    def run(
        self,
        mode: str,
        timeout: float = 5,
        stopping: Callable[[], bool] = lambda: False,
        **payload: object,
    ) -> str:
        self.launch.env["MODE"] = mode
        return process.execute(
            self.launch,
            self.directory,
            self.directory / "out",
            {"prompt": "partial", **payload},
            time.monotonic() + timeout,
            stopping,
            self.receive,
        )


@pytest.fixture
def attempt(tmp_path: Path) -> _Attempt:
    return _Attempt(tmp_path)


def test_ordered_callbacks_and_private_environment(attempt: _Attempt, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("UNTRUSTED", "private")
    prompt = "한 줄\n" * 50000
    assert attempt.run("good", backend="known", prompt=prompt) == "end_turn"
    assert attempt.events == [
        {"type": "ready", "backend": "known"},
        {"type": "text", "text": prompt},
        {"type": "artifact", "kind": "file", "path": "report"},
        {"type": "done", "stopReason": "end_turn"},
    ]
    assert "DISPATCH_OUTPUT_DIR" not in attempt.launch.env


@pytest.mark.parametrize("version", ["v22.12.9", "v21.99.0", "private diagnostics"])
def test_bad_node_never_starts_bridge(attempt: _Attempt, version: str) -> None:
    attempt.launch.env["VERSION"] = version
    with pytest.raises(Failure, match=r"^DISPATCH_SETUP$"):
        attempt.run("good")
    assert not (attempt.directory / "started").exists()


@pytest.mark.parametrize("mode", ["probe", "write", "read", "shutdown"])
def test_deadline_covers_stalled_io_and_shutdown(attempt: _Attempt, mode: str) -> None:
    start = time.monotonic()
    with pytest.raises(Failure, match=r"^DISPATCH_TIMEOUT$"):
        attempt.run(mode, timeout=1, prompt="x" * 1024 * 1024)
    assert time.monotonic() - start < 6
    if mode == "shutdown":
        assert attempt.events[-1]["type"] == "done"


@pytest.mark.parametrize("stop", [True, False])
def test_partial_and_matching_reply_survive_cancellation(attempt: _Attempt, stop: bool) -> None:
    code = "DISPATCH_STOPPED" if stop else "DISPATCH_TIMEOUT"
    with pytest.raises(Failure, match=code):
        attempt.run("cancel", timeout=1, stopping=lambda: stop and len(attempt.events) == 2)
    assert attempt.events[1:] == [
        {"type": "text", "text": "partial"},
        {"type": "done", "stopReason": "cancelled"},
    ]


def test_unresponsive_group_loses_its_lock(attempt: _Attempt) -> None:
    with pytest.raises(Failure, match="DISPATCH_STOPPED"):
        attempt.run("group", stopping=lambda: (attempt.directory / "locked").exists())
    assert attempt.events[-1] == {"type": "text", "text": "partial"}
    with (attempt.directory / "lock").open() as lock:
        # Both the leader and its descendant hold this lock until they die.
        deadline = time.monotonic() + 2
        while True:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                assert time.monotonic() < deadline
                time.sleep(0.02)


@pytest.mark.parametrize("mode", ["model", "unknown", "malformed", "failed", "no-done"])
def test_only_known_failures_surface(attempt: _Attempt, mode: str, capfd: pytest.CaptureFixture[str]) -> None:
    code = "DISPATCH_MODEL" if mode == "model" else "DISPATCH_TRANSPORT"
    with pytest.raises(Failure, match=f"^{code}$"):
        attempt.run(mode)
    assert capfd.readouterr() == ("", "")


def test_wrong_backend_cannot_submit(attempt: _Attempt) -> None:
    with pytest.raises(Failure, match="DISPATCH_SESSION"):
        attempt.run("good", backend="other")
    assert not attempt.events
    assert not (attempt.directory / "submitted").exists()


def test_stop_after_checkpoint_cannot_submit(attempt: _Attempt) -> None:
    with pytest.raises(Failure, match="DISPATCH_STOPPED"):
        attempt.run("good", stopping=lambda: bool(attempt.events))
    assert [event["type"] for event in attempt.events] == ["ready", "unsent"]
    assert not (attempt.directory / "submitted").exists()


def test_confirmation_already_queued_when_cancel_pipe_closes(attempt: _Attempt) -> None:
    with pytest.raises(Failure, match="DISPATCH_STOPPED"):
        attempt.run("finished", stopping=lambda: len(attempt.events) == 2)
    assert attempt.events[-1] == {"type": "done", "stopReason": "cancelled"}


def test_checkpoint_failure_prevents_submission(attempt: _Attempt, monkeypatch: pytest.MonkeyPatch) -> None:
    def reject(event: dict[str, object]) -> None:
        assert event["type"] == "ready"
        raise Failure("DISPATCH_BUSY")

    monkeypatch.setattr(attempt, "receive", reject)
    with pytest.raises(Failure, match="DISPATCH_BUSY"):
        attempt.run("good")
    assert not (attempt.directory / "submitted").exists()


@pytest.fixture
def workflow(attempt: _Attempt, monkeypatch: pytest.MonkeyPatch) -> Dispatch:
    monkeypatch.setenv("HOME", str(attempt.directory))
    attempt.launch.env["MODE"] = "workflow"
    attempt.launch.argv.append("/trusted/pi-acp")
    monkeypatch.setattr(Config, "launch", lambda self, agent: attempt.launch)
    return Dispatch()


def test_malformed_chunk_preserves_batch(workflow: Dispatch, tmp_path: Path) -> None:
    jobs = tmp_path / "jobs.json"
    jobs.write_text(json.dumps([{"target": "pi", "prompt": p} for p in ("malformed", "valid")]))
    report = workflow.execute(Request("parallel", file=str(jobs)))
    first, second = report["results"]
    assert first["code"] == "DISPATCH_TRANSPORT" and first["partial"] and first["text"] == "malformed"
    assert second["code"] == "DISPATCH_OK" and second["text"] == "valid"
    assert workflow.execute(Request("status", identity=report["run_id"])) == report
    with pytest.raises(Failure, match="DISPATCH_BUSY"):
        workflow.execute(Request("resume", identity=first["session_id"], prompt="unsafe"))


def test_resume_after_stop_before_go(workflow: Dispatch, monkeypatch: pytest.MonkeyPatch) -> None:
    fresh = workflow.execute(Request("run", target=("pi",), prompt="initial"))
    identity = fresh["results"][0]["session_id"]
    original = Session.submit

    def stop_on_ready(session: Session, backend: str) -> None:
        original(session, backend)
        assert session.attempt_id
        assert Store().stop(session.attempt_id)["state"] == "requested"

    with monkeypatch.context() as patch:
        patch.setattr(Session, "submit", stop_on_ready)
        stopped = workflow.execute(Request("resume", identity=identity, prompt="blocked"))
        assert stopped["results"][0]["code"] == "DISPATCH_STOPPED"
    follow = workflow.execute(Request("resume", identity=identity, prompt="allowed"))
    assert follow["results"][0]["code"] == "DISPATCH_OK"
    with Store().session(identity) as session:
        assert session.backend == "initial"
        assert (session.cwd / "sent").read_text().splitlines() == ["initial", "allowed"]
