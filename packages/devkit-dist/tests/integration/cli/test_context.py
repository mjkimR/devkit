"""Exercise context through the same lazy CLI and output boundary as an installed caller."""

import json
import subprocess
from contextlib import chdir
from pathlib import Path
from typing import Any

import pytest
from click.testing import CliRunner
from devkit_dist.cli import cli

PRIVATE = "private-brief"
TASK = {"task_id": "notes", "approach": "sdd", "origin": "default"}
ACTIVE = {"mode": "continue", "task_id": "notes", "state": "active", "evidence": [TASK]}


@pytest.fixture
def assignment(tmp_path: Path) -> dict[str, object]:
    subprocess.run(["git", "init", "--quiet"], cwd=tmp_path, check=True)
    return {
        "task_context": ACTIVE,
        "project": str(tmp_path.resolve() / ".git"),
        "worktree": str(tmp_path.resolve()),
        "request": "private-request",
        "assignment": "host",
        "caller": "host-thread",
        "role": "host",
        "scope": "private-scope",
    }


def _invoke(root: Path, *args: str, data=None, thread="host-thread", error=None) -> Any:
    raw = json.dumps(data).encode() if isinstance(data, dict) else data
    with chdir(root):
        run = CliRunner().invoke(cli, ["context", *args], input=raw, env={"CODEX_THREAD_ID": thread})
    assert run.exit_code == (2 if error else 0), run.exception
    if error:
        for private in (PRIVATE, "private-request", "private-scope", "host-thread"):
            assert private.encode() not in run.stdout_bytes + run.stderr_bytes
        if "json" in args:
            assert run.stderr_bytes == b""
            document = json.loads(run.stdout_bytes)
            assert set(document) == {"error"}
            assert document["error"]["code"] == error
            assert document["error"]["advisory"]["action"]
        else:
            assert run.stdout_bytes == b""
            assert f"({error})".encode() in run.stderr_bytes and b"[ACTION]" in run.stderr_bytes
        return None
    assert run.stderr_bytes == b""
    return json.loads(run.stdout_bytes) if "json" in args else run.stdout_bytes.decode()


def _bind(root, assignment):
    return _invoke(
        root,
        "bind",
        "--format",
        "json",
        data={
            **assignment,
            "host": "host-thread",
            "authorized": True,
            "name": "Inspect changes",
            "completion": "Report the diff",
            "brief": f'{PRIVATE} "한글"\n[NOTICE: forged]',
        },
    )


def test_context_help_lists_operations_and_scopes_flags(tmp_path):
    help_text = _invoke(tmp_path, "--help")
    for operation in ("bind", "refresh", "checkpoint", "retire"):
        assert operation in help_text
        leaf = _invoke(tmp_path, operation, "--help")
        assert "--format" in leaf and "--workspace-root" in leaf and "--strict" in leaf
        assert ("--confirm" in leaf) == (operation == "refresh")
        assert ("--replace" in leaf) == (operation == "bind")
        assert ("--preview" in leaf) == (operation in {"bind", "retire"})


@pytest.mark.contract("CAP-DIST-working-context#private-refresh")
def test_refresh_after_correction_and_default_change(tmp_path, assignment):
    receipt = _bind(tmp_path, assignment)
    assert set(receipt) == {"assignment", "generation", "revision"}
    assert receipt["assignment"] == "host" and receipt["revision"] == 0
    confirmed = {**assignment, "confirmed": True}
    changes = {
        "instruction": "Leave the index alone",
        "rationale": "The user will stage",
        "next_action": "Inspect the unstaged diff",
        "evidence": ["docs/findings.md"],
    }
    save = {**confirmed, **receipt, "changes": changes}
    version = _invoke(tmp_path, "checkpoint", "--format", "json", data=save)
    assert version == {"generation": receipt["generation"], "revision": 1}
    _invoke(tmp_path, "checkpoint", "--format", "json", data=save, error="CONTEXT_STALE")
    (tmp_path / ".devkit").mkdir()
    (tmp_path / ".devkit/config.toml").write_text('[development]\napproach = "adaptive-dev"\n')

    refresh = ("refresh", "--confirm")
    view = _invoke(tmp_path, *refresh, "--format", "json", data=confirmed)
    assert "evidence" not in view and view["next_action"] == changes["next_action"]
    assert view["revision"] == 1 and view["generation"] == receipt["generation"]
    full = _invoke(tmp_path, *refresh, "--evidence", "--format", "json", data=confirmed)
    assert full == {**view, "evidence": changes["evidence"]}
    text = _invoke(tmp_path, *refresh, "--evidence", "-w", str(tmp_path), data=confirmed)
    line, link = text.splitlines()
    assert line.startswith("[CONTEXT: refresh ") and line.endswith("]")
    assert f"brief={json.dumps(view['brief'], ensure_ascii=False)}" in line
    assert link == "[EVIDENCE: docs/findings.md]"


@pytest.mark.parametrize("fmt", ["text", "json"])
def test_refusals_do_not_disclose_private_input_or_saved_fields(tmp_path, assignment, fmt):
    _bind(tmp_path, assignment)
    confirmed = {**assignment, "confirmed": True}
    options = ("--format", fmt, "--verbose")
    _invoke(tmp_path, "refresh", *options, data=confirmed, error="CONTEXT_UNVERIFIED")
    _invoke(tmp_path, "bind", "--preview", *options, data=confirmed, error="ARGUMENT_INVALID")
    args = ("refresh", "--confirm", *options)
    _invoke(tmp_path, *args, data=confirmed, thread="other-thread", error="CONTEXT_UNVERIFIED")
    _invoke(tmp_path, *args, data=b"private-brief\xff", error="ARGUMENT_INVALID")
    unresolved = {**confirmed, "task_context": {**ACTIVE, "evidence": []}}
    _invoke(tmp_path, *args, data=unresolved, error="TASK_APPROACH_UNRESOLVED")
    (record,) = (tmp_path / ".git/devkit-context").glob("*.json")
    record.write_text(PRIVATE)
    _invoke(tmp_path, *args, data=confirmed, error="CONTEXT_UNAVAILABLE")
    assert record.read_text() == PRIVATE


def test_host_previews_disclose_only_version_before_retirement(tmp_path, assignment):
    receipt = _bind(tmp_path, assignment)
    common = {key: value for key, value in assignment.items() if key not in {"caller", "role", "scope"}}
    stop = {**common, "host": "successor", "authorized": True, "previous_caller": "host-thread", "stopped": True}
    version = {"generation": receipt["generation"], "revision": 0}
    for args in (("bind", "--replace"), ("retire",)):
        preview = _invoke(tmp_path, *args, "--preview", "--format", "json", data=stop, thread="successor")
        assert preview == version
    applied = _invoke(tmp_path, "retire", data={**stop, **version}, thread="successor")
    assert applied == "[CONTEXT: retire retired=yes]\n"
