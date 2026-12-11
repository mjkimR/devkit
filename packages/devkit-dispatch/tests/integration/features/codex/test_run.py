"""``devkit codex run`` and ``resume`` against a stub Codex executable (AC-01 to AC-07, AC-11 to AC-13)."""

from __future__ import annotations

import json
import os
import re
import time
from pathlib import Path
from typing import Any

import pytest
from click.testing import CliRunner, Result
from devkit_dist.cli import cli
from dispatchsupport.codex import (
    FINAL_MESSAGE,
    SECRET_COMMAND,
    SECRET_MESSAGE,
    SECRET_OUTPUT,
    SESSION,
    CodexStub,
    init_repo,
)

FIELDS = {
    "session_id",
    "exit_code",
    "sandbox",
    "model",
    "effort",
    "workspace",
    "workspace_fingerprint",
    "timed_out",
    "saved_log",
    "error_events",
    "stderr",
    "final_message",
    "errors",
}


def _invoke(*args: str, input: str | None = None) -> Result:
    return CliRunner().invoke(cli, ["codex", *args], input=input)


def _run(
    workdir: Path, *extra: str, sandbox: str = "workspace-write", model: str = "gpt-test", effort: str = "high"
) -> list[str]:
    return ["run", "--cd", str(workdir), "--sandbox", sandbox, "--model", model, "--effort", effort, *extra]


def _json(result: Result) -> dict[str, Any]:
    assert "Traceback" not in result.output, result.output
    return json.loads(result.stdout)


def _option(argv: list[str], name: str) -> list[str]:
    return [argv[i + 1] for i, arg in enumerate(argv) if arg == name]


def _assert_no_devkit_fix(document: dict[str, Any]) -> None:
    for error in [*document.get("errors", []), *([document["error"]] if "error" in document else [])]:
        assert "devkit" not in (error["advisory"].get("fix") or "")


def test_a_run_starts_one_session_and_reports_the_filtered_result(codex_stub: CodexStub, tmp_path: Path) -> None:
    repo = init_repo(tmp_path / "repo")
    result = _invoke(*_run(repo, "--prompt", "x", "--format", "json"))
    assert result.exit_code == 0, result.output
    document = _json(result)
    assert set(document) == FIELDS
    assert document["session_id"] == SESSION
    assert (document["exit_code"], document["sandbox"], document["model"], document["effort"]) == (
        0,
        "workspace-write",
        "gpt-test",
        "high",
    )
    assert document["workspace_fingerprint"].startswith("sha256:")
    assert document["errors"] == [] and document["error_events"] == []
    assert document["final_message"] == FINAL_MESSAGE
    for secret in (SECRET_COMMAND, SECRET_OUTPUT[:30], SECRET_MESSAGE):
        assert secret not in result.output
    (call,) = codex_stub.calls()
    argv = call["argv"]
    assert argv[0] == "exec" and argv[-2:] == ["--json", "-"]
    assert _option(argv, "--cd") == [str(repo)]
    assert _option(argv, "--sandbox") == ["workspace-write"]
    assert _option(argv, "--model") == ["gpt-test"]
    assert _option(argv, "-c") == ['model_reasoning_effort="high"']
    assert "--skip-git-repo-check" not in argv and "--worktree" not in argv
    assert call["prompt"] == "x\n"

    from_stdin = _invoke(*_run(repo, "--format", "json"), input="x")
    assert from_stdin.exit_code == 0, from_stdin.output
    assert codex_stub.calls()[1] == call


def test_text_output_is_sentinel_lines_then_the_final_message(codex_stub: CodexStub, tmp_path: Path) -> None:
    plain = tmp_path / "plain"
    plain.mkdir()
    result = _invoke(*_run(plain, "--prompt", "x", sandbox="read-only"))
    assert result.exit_code == 0, result.output
    assert result.stdout.splitlines() == [
        f"[CODEX_RUN: {SESSION} exit_code=0 sandbox=read-only model=gpt-test effort=high workspace={plain.resolve()}"
        " fingerprint=not-git error_events=0 timed_out=no saved_log=-]",
        "[CODEX_FINAL_MESSAGE: - lines=1]",
        FINAL_MESSAGE,
    ]
    assert "--skip-git-repo-check" in codex_stub.calls()[0]["argv"]


def test_agentkit_variables_are_not_read(
    codex_stub: CodexStub, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("AGENTKIT_CODEX_BIN", str(tmp_path / "missing"))
    monkeypatch.setenv("AGENTKIT_CODEX_MODELS_CACHE", str(tmp_path / "missing.json"))
    result = _invoke(*_run(tmp_path, "--prompt", "x", sandbox="read-only", model="luna"))
    assert result.exit_code == 0, result.output
    assert _option(codex_stub.calls()[0]["argv"], "--model") == ["gpt-6-luna"]


@pytest.mark.parametrize("action", ["run", "resume"])
def test_extra_writable_roots_are_passed_absolute_in_order(
    codex_stub: CodexStub, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, action: str
) -> None:
    repo = init_repo(tmp_path / "repo")
    monkeypatch.chdir(tmp_path)
    head = ["resume", SESSION] if action == "resume" else ["run"]
    args = [*head, "--cd", str(repo), "--sandbox", "workspace-write", "--model", "gpt-test", "--effort", "high"]
    result = _invoke(*args, "--add-dir", "b-dir", "--add-dir", str(tmp_path / "a-dir"), "--prompt", "x")
    assert result.exit_code == 0, result.output
    argv = codex_stub.calls()[0]["argv"]
    assert _option(argv, "--add-dir") == [str(tmp_path.resolve() / "b-dir"), str(tmp_path / "a-dir")]


@pytest.mark.parametrize(
    "extra",
    [["--sandbox", "danger-full-access"], ["--sandbox", "read-only", "--add-dir", "/tmp"]],
    ids=["bypass", "read-only-add-dir"],
)
@pytest.mark.parametrize("action", ["run", "resume"])
def test_no_sandbox_bypass(codex_stub: CodexStub, tmp_path: Path, extra: list[str], action: str) -> None:
    head = ["resume", SESSION] if action == "resume" else ["run"]
    args = [*head, "--cd", str(tmp_path), "--model", "gpt-test", "--effort", "high", *extra, "--prompt", "x"]
    for output in ([], ["--format", "json"]):
        result = _invoke(*args, *output)
        assert result.exit_code == 2, result.output
        assert "ARGUMENT_INVALID" in result.output
    assert _json(result)["error"]["code"] == "ARGUMENT_INVALID"
    assert codex_stub.calls() == []


def test_a_resume_carries_the_run_options_and_reports_the_same_fields(codex_stub: CodexStub, tmp_path: Path) -> None:
    repo = init_repo(tmp_path / "repo")
    run = _invoke(*_run(repo, "--prompt", "x", "--format", "json"))
    resumed = _invoke(
        "resume",
        SESSION,
        "--cd",
        str(repo),
        "--model",
        "gpt-test",
        "--effort",
        "high",
        "--prompt",
        "y",
        "--format",
        "json",
    )
    assert resumed.exit_code == 0, resumed.output
    assert set(_json(resumed)) == set(_json(run)) == FIELDS
    assert _json(resumed)["session_id"] == SESSION
    first, second = (call["argv"] for call in codex_stub.calls())
    assert second[0] == "exec" and second[-4:] == ["resume", "--json", SESSION, "-"]
    assert first[:-2] == second[:-4]
    assert codex_stub.calls()[1]["prompt"] == "y\n"


@pytest.mark.parametrize("model", ["luna", "LUNA", "luna-latest", "Luna-Latest"])
def test_a_family_alias_resolves_to_the_newest_listed_model(codex_stub: CodexStub, tmp_path: Path, model: str) -> None:
    result = _invoke(*_run(tmp_path, "--prompt", "x", "--format", "json", sandbox="read-only", model=model))
    assert result.exit_code == 0, result.output
    assert _json(result)["model"] == "gpt-6-luna"
    assert _option(codex_stub.calls()[0]["argv"], "--model") == ["gpt-6-luna"]


@pytest.mark.parametrize("cache", ["missing", "not-a-models-list", "unparseable"])
def test_an_alias_without_a_usable_cache_is_refused(codex_stub: CodexStub, tmp_path: Path, cache: str) -> None:
    if cache == "missing":
        codex_stub.cache.unlink()
    elif cache == "not-a-models-list":
        codex_stub.write_cache({"models": {"gpt-6-astra": {}}})
    else:
        codex_stub.cache.write_text("{not json", encoding="utf-8")
    result = _invoke(*_run(tmp_path, "--prompt", "x", "--format", "json", sandbox="read-only", model="astra"))
    assert result.exit_code != 0
    assert _json(result)["error"]["code"] == "CODEX_MODEL_INVALID"
    assert codex_stub.calls() == []


def test_a_concrete_slug_without_a_cache_runs_as_given(codex_stub: CodexStub, tmp_path: Path) -> None:
    codex_stub.cache.unlink()
    result = _invoke(*_run(tmp_path, "--prompt", "x", sandbox="read-only", model="gpt-9-new", effort="medium"))
    assert result.exit_code == 0, result.output
    assert _option(codex_stub.calls()[0]["argv"], "--model") == ["gpt-9-new"]


@pytest.mark.parametrize(
    ("model", "effort"), [("gpt-test", "High"), ("gpt-test", 'x"y'), ("gpt-test", ""), ("gpt-6-luna", "low")]
)
def test_an_effort_outside_the_grammar_or_the_listed_levels_is_refused_before_launch(
    codex_stub: CodexStub, tmp_path: Path, model: str, effort: str
) -> None:
    result = _invoke(
        *_run(tmp_path, "--prompt", "x", "--format", "json", sandbox="read-only", model=model, effort=effort)
    )
    assert result.exit_code == 2, result.output
    assert _json(result)["error"]["code"] == "ARGUMENT_INVALID"
    assert codex_stub.calls() == []


def test_worktree_runs_are_forwarded_and_refused_when_read_only(codex_stub: CodexStub, tmp_path: Path) -> None:
    repo = init_repo(tmp_path / "repo")
    assert _invoke(*_run(repo, "--worktree", "--prompt", "x")).exit_code == 0
    assert "--worktree" in codex_stub.calls()[0]["argv"]
    refused = _invoke(*_run(repo, "--worktree", "--prompt", "x", "--format", "json", sandbox="read-only"))
    assert refused.exit_code == 2 and _json(refused)["error"]["code"] == "ARGUMENT_INVALID"
    assert len(codex_stub.calls()) == 1


def test_an_end_of_run_git_failure_keeps_the_session_and_final_message(
    codex_stub: CodexStub, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    codex_stub.mode(monkeypatch, "corrupt_index")
    repo = init_repo(tmp_path / "repo")
    result = _invoke(*_run(repo, "--prompt", "x", "--format", "json"))
    assert result.exit_code == 2
    document = _json(result)
    assert (document["session_id"], document["final_message"]) == (SESSION, FINAL_MESSAGE)
    assert document["workspace_fingerprint"] is None
    (error,) = document["errors"]
    assert error["code"] == "CODEX_GIT_FAILED"
    details = " ".join(error["advisory"]["details"])
    assert SESSION in details and FINAL_MESSAGE in details

    text_repo = init_repo(tmp_path / "text-repo")
    text = _invoke(*_run(text_repo, "--prompt", "x"))
    assert text.exit_code == 2
    assert text.stdout.startswith(f"[CODEX_RUN: {SESSION} ") and " fingerprint=- " in text.stdout
    assert FINAL_MESSAGE in text.stdout
    assert "(CODEX_GIT_FAILED)" in text.stderr and "sha256:" not in text.output


@pytest.mark.parametrize(
    ("mode", "code", "session", "has_events"),
    [
        ("quota", "CODEX_QUOTA", "thr-quota", False),
        ("auth", "CODEX_AUTH", "thr-auth", False),
        ("fail", "CODEX_FAILED", "thr-fail", False),
        ("fail_event", "CODEX_FAILED", "thr-err", True),
        ("error_event", "CODEX_FAILED", "thr-err", True),
        ("invalid_line", "CODEX_FAILED", "thr-bad", False),
        ("array_line", "CODEX_FAILED", "thr-bad", False),
    ],
)
def test_codex_failures_are_coded_and_keep_the_session(
    codex_stub: CodexStub,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    mode: str,
    code: str,
    session: str,
    has_events: bool,
) -> None:
    codex_stub.mode(monkeypatch, mode)
    result = _invoke(*_run(tmp_path, "--prompt", "x", "--format", "json", sandbox="read-only"))
    assert result.exit_code == 1, result.output
    document = _json(result)
    assert document["session_id"] == session
    assert [error["code"] for error in document["errors"]] == [code]
    assert bool(document["error_events"]) is has_events
    _assert_no_devkit_fix(document)
    text = _invoke(*_run(tmp_path, "--prompt", "x", sandbox="read-only"))
    assert text.exit_code == 1 and "Traceback" not in text.output
    assert text.stdout.startswith(f"[CODEX_RUN: {session} ")
    assert f"({code})" in text.stderr


def test_unknown_events_are_counted_and_ignored(
    codex_stub: CodexStub, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    codex_stub.mode(monkeypatch, "unknown_event")
    result = _invoke(*_run(tmp_path, "--prompt", "x", "--format", "json", sandbox="read-only"))
    assert result.exit_code == 0, result.output
    assert _json(result)["final_message"] == FINAL_MESSAGE


def test_a_timeout_stops_the_run(codex_stub: CodexStub, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    codex_stub.mode(monkeypatch, "slow")
    pids = tmp_path / "pids"
    monkeypatch.setenv("STUB_PIDS", str(pids))
    started = time.monotonic()
    result = _invoke(*_run(tmp_path, "--timeout", "1s", "--prompt", "x", "--format", "json", sandbox="read-only"))
    assert time.monotonic() - started < 20  # the stub sleeps 30 s; only the group kill ends it sooner
    assert result.exit_code == 1, result.output
    document = _json(result)
    assert (document["timed_out"], document["exit_code"], document["session_id"]) == (True, 124, "thr-slow")
    assert document["errors"][0]["code"] == "CODEX_TIMEOUT"
    for pid in (int(value) for value in pids.read_text().split()):
        deadline = time.monotonic() + 10
        while _alive(pid):
            assert time.monotonic() < deadline, f"process {pid} outlived the timeout"
            time.sleep(0.05)


def _alive(pid: int) -> bool:
    try:
        waited, _ = os.waitpid(pid, os.WNOHANG)
    except ChildProcessError:
        waited = 0
    if waited == pid:
        return False
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    return True


def test_a_failed_command_inside_a_completed_turn_is_not_a_run_failure(
    codex_stub: CodexStub, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    codex_stub.mode(monkeypatch, "failed_command")
    result = _invoke(*_run(tmp_path, "--prompt", "x", "--format", "json", sandbox="read-only"))
    assert result.exit_code == 0, result.output
    document = _json(result)
    assert (document["error_events"], document["errors"], document["final_message"]) == ([], [], FINAL_MESSAGE)
    assert "401" not in result.stdout


def test_a_missing_codex_executable(codex_stub: CodexStub, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DEVKIT_CODEX_BIN", str(tmp_path / "no-codex"))
    result = _invoke(*_run(tmp_path, "--prompt", "x", "--format", "json", sandbox="read-only"))
    assert result.exit_code == 2
    error = _json(result)["error"]
    assert (error["code"], error["advisory"]["actor"]) == ("CODEX_NOT_INSTALLED", "USER")
    _assert_no_devkit_fix(_json(result))


def test_the_raw_log_is_opt_in_and_owner_only(codex_stub: CodexStub, tmp_path: Path) -> None:
    repo = init_repo(tmp_path / "repo")
    log = tmp_path / "logs" / "events.jsonl"
    result = _invoke(*_run(repo, "--save-log", str(log), "--prompt", "x", "--format", "json"))
    assert result.exit_code == 0, result.output
    assert _json(result)["saved_log"] == str(log.resolve())
    assert log.stat().st_mode & 0o777 == 0o600
    raw = log.read_text(encoding="utf-8")
    assert SECRET_OUTPUT in raw and SECRET_COMMAND in raw and SECRET_MESSAGE in raw
    log.unlink()

    assert _invoke(*_run(repo, "--prompt", "x")).exit_code == 0
    written = [
        path
        for path in tmp_path.rglob("*")
        if path.is_file() and path != codex_stub.executable and SECRET_OUTPUT.encode() in path.read_bytes()
    ]
    assert written == []
    assert list(codex_stub.state.glob("run-*")) == []


def test_the_raw_log_never_follows_a_symbolic_link(codex_stub: CodexStub, tmp_path: Path) -> None:
    victim = tmp_path / "victim.txt"
    victim.write_text("precious", encoding="utf-8")
    victim.chmod(0o644)
    link = tmp_path / "events.jsonl"
    link.symlink_to(victim)
    result = _invoke(*_run(tmp_path, "--save-log", str(link), "--prompt", "x", "--format", "json", sandbox="read-only"))
    assert result.exit_code == 2
    assert _json(result)["error"]["code"] == "ARGUMENT_INVALID"
    assert (victim.read_text(encoding="utf-8"), victim.stat().st_mode & 0o777) == ("precious", 0o644)
    assert codex_stub.calls() == []


def test_the_group_lists_its_commands_and_imports_no_harness() -> None:
    result = CliRunner().invoke(cli, ["codex", "--help"])
    assert result.exit_code == 0, result.output
    commands = result.output.split("Commands:", 1)[1].split()
    assert {"run", "resume", "status", "fingerprint"} <= set(commands)
    source = Path(__file__).resolve().parents[4] / "src" / "devkit_dispatch"
    importing = [
        path.name
        for path in source.rglob("*.py")
        if re.search(r"^\s*(from|import) devkit_agt\b", path.read_text(), re.M)
    ]
    assert importing == []
