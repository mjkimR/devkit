"""Argument checks and the ``codex exec`` command line (AC-02, AC-03, AC-07)."""

from __future__ import annotations

from pathlib import Path

import pytest
from devkit.advisory import ArgumentError
from devkit_dispatch.features.codex.services.arguments import (
    build_command,
    check_add_dirs,
    check_effort,
    check_model,
    check_prompt,
    check_sandbox,
    check_session_id,
    check_workdir,
    check_worktree,
    timeout_seconds,
)


@pytest.mark.parametrize("sandbox", ["danger-full-access", "", "WORKSPACE-WRITE", "none"])
def test_only_the_two_sandboxes_are_accepted(sandbox: str) -> None:
    with pytest.raises(ArgumentError) as caught:
        check_sandbox(sandbox)
    assert caught.value.code == "ARGUMENT_INVALID"
    assert [check_sandbox(name) for name in ("workspace-write", "read-only")] == ["workspace-write", "read-only"]


def test_add_dirs_become_absolute_in_order(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    resolved = check_add_dirs("workspace-write", ("b", str(tmp_path / "a"), "b/../c"))
    assert resolved == (tmp_path.resolve() / "b", tmp_path.resolve() / "a", tmp_path.resolve() / "c")


@pytest.mark.parametrize(("sandbox", "dirs"), [("read-only", ("/tmp",)), ("workspace-write", (" ",))])
def test_add_dir_is_refused_with_read_only_or_empty(sandbox: str, dirs: tuple[str, ...]) -> None:
    with pytest.raises(ArgumentError):
        check_add_dirs(sandbox, dirs)
    assert check_add_dirs("read-only", ()) == ()


@pytest.mark.parametrize("effort", ["High", 'x"y', "", "x y", "high\n", "med-ium", "é"])
def test_effort_must_be_one_lower_case_word(effort: str) -> None:
    with pytest.raises(ArgumentError):
        check_effort(effort)
    assert check_effort("xhigh") == "xhigh"


@pytest.mark.parametrize("value", ["-x", "--json", "", "a b", "a\nb"])
def test_session_ids_and_models_never_read_as_options(value: str) -> None:
    with pytest.raises(ArgumentError):
        check_session_id(value)
    with pytest.raises(ArgumentError):
        check_model(value)
    assert check_session_id("0199a-thr_1") == "0199a-thr_1"
    assert check_model("gpt-6.2-astra") == "gpt-6.2-astra"


@pytest.mark.parametrize(("value", "seconds"), [("600s", 600), ("30m", 1800), ("1h", 3600), (" 45 ", 45), (None, None)])
def test_timeouts_parse_to_seconds(value: str | None, seconds: int | None) -> None:
    assert timeout_seconds(value) == seconds


@pytest.mark.parametrize("value", ["0s", "10x", "-5", "", "1.5m", "999999999h"])
def test_invalid_timeouts_are_argument_errors(value: str) -> None:
    with pytest.raises(ArgumentError):
        timeout_seconds(value)


def test_workdir_and_prompt_checks(tmp_path: Path) -> None:
    assert check_workdir(tmp_path) == tmp_path.resolve()
    for bad in (tmp_path / "missing", "", "  "):
        with pytest.raises(ArgumentError):
            check_workdir(bad)
    with pytest.raises(ArgumentError):
        check_prompt(" \n")
    assert check_prompt("go") == "go"


@pytest.mark.parametrize(
    ("resume", "sandbox", "in_git"),
    [(True, "workspace-write", True), (False, "read-only", True), (False, "workspace-write", False)],
)
def test_worktree_needs_a_fresh_workspace_write_git_run(resume: bool, sandbox: str, in_git: bool) -> None:
    with pytest.raises(ArgumentError):
        check_worktree(True, resume=resume, sandbox=sandbox, in_git=in_git, workdir=Path("/w"))
    check_worktree(True, resume=False, sandbox="workspace-write", in_git=True, workdir=Path("/w"))
    check_worktree(False, resume=resume, sandbox=sandbox, in_git=in_git, workdir=Path("/w"))


def _command(**overrides: object) -> list[str]:
    options: dict = {
        "workdir": Path("/w"),
        "sandbox": "workspace-write",
        "model": "gpt-6-luna",
        "effort": "high",
        "in_git": True,
        "worktree": False,
        "add_dirs": (),
        "session_id": None,
    }
    options.update(overrides)
    return build_command("/bin/codex", **options)


def test_a_run_command_line() -> None:
    assert _command() == [
        "/bin/codex",
        "exec",
        "--cd",
        "/w",
        "--sandbox",
        "workspace-write",
        "--model",
        "gpt-6-luna",
        "-c",
        'model_reasoning_effort="high"',
        "--json",
        "-",
    ]


def test_a_resume_command_line_carries_the_same_options_and_extra_roots() -> None:
    command = _command(session_id="thr-1", add_dirs=(Path("/a"), Path("/b")), in_git=False)
    assert command[:2] == ["/bin/codex", "exec"]
    assert command[-4:] == ["resume", "--json", "thr-1", "-"]
    assert "--skip-git-repo-check" in command
    assert [command[i + 1] for i, arg in enumerate(command) if arg == "--add-dir"] == ["/a", "/b"]
    assert command.index("--add-dir") < command.index("resume")


def test_the_worktree_flag_is_forwarded_and_the_effort_is_rechecked() -> None:
    assert "--worktree" in _command(worktree=True)
    with pytest.raises(ArgumentError):
        _command(effort='high" -c x="y')
