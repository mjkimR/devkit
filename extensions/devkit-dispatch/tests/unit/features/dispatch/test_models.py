"""Contracts shared by dispatch callers, workers and saved records."""

from __future__ import annotations

import json
from dataclasses import asdict

from devkit_dispatch.features.dispatch.models import Failure, Job, Launch, Request, Result


def test_request_defaults_leave_selection_and_inputs_unspecified() -> None:
    assert asdict(Request("compare")) == {
        "operation": "compare",
        "target": (),
        "preset": None,
        "model": None,
        "prompt": "",
        "image": (),
        "expect": None,
        "file": None,
        "identity": None,
        "recent": False,
        "jobs": 3,
        "timeout": 300,
    }


def test_assignment_retains_selector_and_captured_inputs_separately_from_launch() -> None:
    job = Job("reviewer", "pi", "model-a", "Review", ("first", "second"), "image")
    launch = Launch("/bin/node", "/acpx/runtime.js", ["/bin/adapter", "--acp"], {"PATH": "/bin"})
    assert (job.target, job.agent, job.model) == ("reviewer", "pi", "model-a")
    assert (job.prompt, job.images, job.expect) == ("Review", ("first", "second"), "image")
    assert (launch.node, launch.runtime) == ("/bin/node", "/acpx/runtime.js")
    assert launch.argv == ["/bin/adapter", "--acp"]
    assert launch.env == {"PATH": "/bin"}


def test_checkpoint_round_trip_preserves_one_attempt_without_affecting_its_peer() -> None:
    first = Result(0, "reviewer", "model-a", "attempt-1", "session-1")
    peer = Result(1, "pi", None, "attempt-2", "session-2")
    first.text = "partial answer"
    first.partial = True
    first.artifacts.append({"kind": "file", "size": 23})
    assert Result(**json.loads(json.dumps(asdict(first)))) == first
    assert asdict(peer) == {
        "index": 1,
        "target": "pi",
        "model": None,
        "attempt_id": "attempt-2",
        "session_id": "session-2",
        "state": "running",
        "code": "DISPATCH_RUNNING",
        "text": "",
        "partial": False,
        "cancellation": "unknown",
        "artifacts": [],
        "path": "",
    }


def test_failure_exposes_only_the_dispatch_code() -> None:
    failure = Failure(code="DISPATCH_SETUP")
    assert failure.code == str(failure) == "DISPATCH_SETUP"
