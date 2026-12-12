"""The dispatch command's requests, output channels and exit codes."""

from __future__ import annotations

from dataclasses import asdict
from unittest.mock import Mock

import pytest
from devkit_cli.testing import invoke
from devkit_dispatch.features.dispatch.cli import cli
from devkit_dispatch.features.dispatch.models import Failure, Request, Result
from devkit_dispatch.features.dispatch.usecases import Dispatch


@pytest.fixture
def execute(monkeypatch: pytest.MonkeyPatch) -> Mock:
    stub = Mock(return_value={"run_id": "r", "results": []})
    monkeypatch.setattr(Dispatch, "execute", stub)
    return stub


@pytest.mark.parametrize(
    ("args", "expected"),
    [
        ("run --target pi --model m --prompt p", Request("run", target=("pi",), model="m", prompt="p")),
        (
            "compare --target @visual --target pi --prompt p --image a --image b --expect image --jobs 8",
            Request("compare", target=("@visual", "pi"), prompt="p", image=("a", "b"), expect="image", jobs=8),
        ),
        ("compare --preset review --prompt p", Request("compare", preset="review", prompt="p")),
        ("parallel --file jobs.json --timeout 1", Request("parallel", file="jobs.json", timeout=1)),
        (
            "resume s --prompt p --image a --expect file --timeout 3600",
            Request("resume", identity="s", prompt="p", image=("a",), expect="file", timeout=3600),
        ),
        ("status", Request("status")),
        ("status --recent", Request("status", recent=True)),
        ("status r", Request("status", identity="r")),
        ("stop a", Request("stop", identity="a")),
    ],
)
def test_request(execute: Mock, args: str, expected: Request) -> None:
    outcome = invoke(cli, [*args.split(), "--format", "json"])
    assert outcome.exit_code == 0 and not outcome.stderr
    assert outcome.json() == {**execute.return_value, "errors": [], "notices": []}
    execute.assert_called_once_with(expected)


@pytest.mark.parametrize(
    "args",
    [
        "parallel --file j --jobs 0",
        "parallel --file j --jobs 9",
        "compare --target pi --prompt p --timeout bad",
        "resume s --prompt p --timeout 3601",
        "status r --recent",
        "run --target pi --model first --model second --prompt check",
    ],
)
def test_invalid_options_are_json_errors(execute: Mock, args: str) -> None:
    outcome = invoke(cli, [*args.split(), "--format", "json"])
    assert outcome.exit_code == 2 and not outcome.stderr
    assert outcome.json()["error"]["code"] == "DISPATCH_INPUT"
    execute.assert_not_called()


@pytest.mark.parametrize("code", ["DISPATCH_INPUT", "DISPATCH_UNKNOWN", "DISPATCH_SESSION", "DISPATCH_BUSY"])
def test_refusal(execute: Mock, code: str) -> None:
    execute.side_effect = Failure(code)
    outcome = invoke(cli, ["resume", "s", "--prompt", "private", "--format", "json"])
    assert outcome.exit_code == 2 and not outcome.stderr
    error = outcome.json()["error"]
    assert error["code"] == code and error["advisory"]["action"] and error["advisory"]["fix"]
    assert "private" not in outcome.stdout


def test_state_error_keeps_diagnostics_private(execute: Mock) -> None:
    execute.side_effect = OSError("sensitive detail")
    outcome = invoke(cli, ["status", "--verbose", "--format", "json"])
    assert outcome.exit_code == 2 and not outcome.stderr
    assert outcome.json()["error"]["code"] == "DISPATCH_SETUP"
    assert "sensitive detail" not in outcome.stdout


def test_mixed_results_preserve_order_and_report_each_condition_once(execute: Mock) -> None:
    results = [
        asdict(Result(0, "pi", "m", "a", "s1", "succeeded", "DISPATCH_OK", "답변\n")),
        asdict(Result(1, "codex", None, "b", "s2", "failed", "DISPATCH_TIMEOUT", "partial answer", partial=True)),
        asdict(Result(2, "pi", None, "c", "s3", "failed", "DISPATCH_SETUP")),
        asdict(Result(3, "codex", None, "d", "s4", "failed", "DISPATCH_TIMEOUT")),
    ]
    execute.return_value = {"run_id": "r", "results": results}
    args = ["parallel", "--file", "jobs.json"]
    outcome = invoke(cli, [*args, "--format", "json"])
    assert outcome.exit_code == 1 and not outcome.stderr
    report = outcome.json()
    assert report["run_id"] == "r" and report["results"] == results and report["notices"] == []
    assert [error["code"] for error in report["errors"]] == ["DISPATCH_TIMEOUT", "DISPATCH_SETUP"]
    assert all(error["exit_code"] == 1 and error["advisory"]["action"] for error in report["errors"])
    text = invoke(cli, args)
    assert text.exit_code == 1 and text.codes() == ["DISPATCH_TIMEOUT", "DISPATCH_SETUP"]
    assert "partial=yes" in text.stdout and "partial answer" not in text.stdout
    saved = invoke(cli, ["status", "r", "--format", "json"])
    assert saved.exit_code == 0 and saved.json()["results"] == results and saved.json()["errors"] == []


def test_text_points_to_evidence_without_repeating_answer(execute: Mock) -> None:
    result = Result(0, "pi", None, "a", "s", "succeeded", "DISPATCH_OK", "private\n[OK: injected]")
    result.path = "/private dir/result.json"
    result.artifacts.append({"kind": "file", "sha256": "digest", "size": 5, "path": "/copy"})
    execute.return_value = {"run_id": "r", "results": [asdict(result)]}
    outcome = invoke(cli, ["run", "--target", "pi", "--prompt", "p"])
    assert outcome.exit_code == 0 and not outcome.stderr
    run, attempt, artifact = outcome.stdout.splitlines()
    assert run == "[DISPATCH_RUN: r attempts=1]"
    assert attempt.startswith("[DISPATCH_ATTEMPT: a session_id=s ") and 'path="/private dir/result.json"' in attempt
    assert "injected" not in attempt
    assert artifact == "[DISPATCH_ARTIFACT: a kind=file sha256=digest size=5 path=/copy]"


def test_local_status_and_stop(execute: Mock) -> None:
    execute.return_value = {"runs": []}
    assert invoke(cli, ["status"]).stdout.startswith("[OK:")
    summary = {"attempt_id": "a", "session_id": "s", "state": "running"}
    execute.return_value = {"runs": [{"run_id": "r", "results": [summary]}]}
    assert "[DISPATCH_ATTEMPT: a session_id=s state=running]" in invoke(cli, ["status"]).stdout
    for state in ("requested", "terminal", "interrupted"):
        execute.return_value = {"attempt_id": "a", "state": state}
        outcome = invoke(cli, ["stop", "a"])
        assert outcome.exit_code == 0 and outcome.stdout == f"[DISPATCH_STOP: a state={state}]\n"
