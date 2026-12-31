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


def _invoke(root: Path, *args: str, data=None, thread: str | None = "host-thread", error=None) -> Any:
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
    for operation in ("bind", "refresh", "checkpoint", "correct", "retire"):
        assert operation in help_text
        leaf = _invoke(tmp_path, operation, "--help")
        assert "--format" in leaf and "--workspace-root" in leaf and "--strict" in leaf
        assert ("--confirm" in leaf) == (operation == "refresh")
        assert ("--replace" in leaf) == (operation == "bind")
        assert ("--preview" in leaf) == (operation in {"bind", "correct", "retire"})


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
    _invoke(tmp_path, "refresh", *options, data=confirmed, thread=None, error="CONTEXT_UNVERIFIED")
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


def test_overview_is_read_only_and_close_is_assignment_specific(tmp_path, assignment):
    def command(*args, **kwargs):
        return _invoke(tmp_path, *args, "--format", "json", **kwargs)

    nav = assignment | {"assignment": "nav"}
    search = assignment | {"assignment": "lookup"}
    other = search | {"task_context": ACTIVE | {"task_id": "two", "evidence": [TASK | {"task_id": "two"}]}}
    versions = []
    for proof, name in ((nav, "navigation"), (search, "search"), (other, "search")):
        binding = proof | {
            "name": name,
            "host": "host-thread",
            "authorized": True,
            "completion": "report",
            "brief": PRIVATE,
            "tags": [name],
        }
        receipt = command("bind", data=binding)
        versions.append(
            command(
                "checkpoint",
                data=proof
                | receipt
                | {
                    "confirmed": True,
                    "changes": {"pending": name, "next_action": "read", "progress": "long", "evidence": ["link"]},
                },
            )
        )
    views = command("refresh")["contexts"]
    assert [(row["task_id"], row["pending"]) for row in views] == [
        ("notes", "navigation"),
        ("notes", "search"),
        ("two", "search"),
    ]
    assert all(not row.keys() & {"progress", "evidence", "brief"} for row in views)
    assert command("refresh", "--tag", "search")["contexts"] == views[1:]
    for args in (("search",), ("--tag", "missing"), ("absent",)):
        command("refresh", *args, error="CONTEXT_UNVERIFIED")
    for args in (("--task-id", "two"), ("search", "--confirm"), ("--tag", "search", "--evidence"), ("--evidence",)):
        command("refresh", *args, error="ARGUMENT_INVALID")
    detail = command("refresh", "search", "--task-id", "notes", "--evidence")
    assert detail["evidence"] == ["link"] and detail["task_id"] == "notes"
    change = (
        nav | versions[0] | {"confirmed": True, "changes": {"progress": "preserve search result", "evidence": ["link"]}}
    )
    assert command("checkpoint", data=change)["revision"] == 2
    command("checkpoint", data={k: v for k, v in change.items() if k != "assignment"}, error="CONTEXT_UNVERIFIED")
    stop = {k: v for k, v in search.items() if k not in ("caller", "scope", "role")}
    stop.update(host="host-thread", authorized=True, previous_caller="host-thread", stopped=True)
    command("retire", "--preview", data=stop | {"stopped": False}, error="CONTEXT_UNVERIFIED")
    assert command("retire", "--preview", data=stop) == versions[1]
    assert command("retire", data=stop | versions[1]) == {"retired": True}
    assert command("refresh", "navigation")["progress"] == "preserve search result"
    assert command("refresh", "search")["task_id"] == "two"
    command(
        "checkpoint",
        data=search | versions[1] | {"confirmed": True, "changes": {"pending": "late"}},
        error="CONTEXT_STALE",
    )
    assert len(command("refresh")["contexts"]) == 2


@pytest.mark.parametrize("fmt", ["json", "text"])
def test_pre_native_notes_are_confirmed_only_and_bad_keys_fail_closed(tmp_path, assignment, fmt):
    _bind(tmp_path, assignment)
    (path,) = (tmp_path / ".git/devkit-context").glob("*.json")
    record = json.loads(path.read_bytes())
    record.pop("tags")
    record["version"] = 1
    path.write_text(json.dumps(record))
    args = ("--format", fmt)
    _invoke(tmp_path, "refresh", *args, error="CONTEXT_UNVERIFIED")
    assert _invoke(tmp_path, "refresh", "--confirm", *args, data=assignment | {"confirmed": True})
    path.rename(path.with_name("bad.json"))
    _invoke(tmp_path, "refresh", *args, error="CONTEXT_UNAVAILABLE")


@pytest.mark.parametrize("replace", [False, True])
@pytest.mark.parametrize("unsafe", ["permissions", "link"])
def test_check_outgoing_hold_before_changing_the_note(tmp_path, assignment, replace, unsafe):
    receipt = _bind(tmp_path, assignment)
    common = {key: value for key, value in assignment.items() if key not in {"caller", "role", "scope"}}
    host = dict(host="host-thread", authorized=True)
    report = common | host | receipt | {"shared": True, "caller": "host-thread"}
    _invoke(tmp_path, "bind", data=report)
    folder = tmp_path / ".git/devkit-context"
    (hold,) = folder.glob("*.hold")
    (note,) = folder.glob("*.json")
    before = note.read_bytes()
    if unsafe == "permissions":
        hold.chmod(0o644)
        error = "CONTEXT_UNAVAILABLE"
    else:
        hold.unlink()
        hold.symlink_to(note)
        error = "PATH_UNSAFE"
    request = (
        common | receipt | {"host": "successor", "authorized": True, "previous_caller": "host-thread", "stopped": True}
    )
    if replace:
        request.update(
            role="host", caller="successor", scope="private-scope", name="fresh", completion="done", brief=PRIVATE
        )
    operation = ("bind", "--replace") if replace else ("retire",)
    _invoke(tmp_path, *operation, data=request, thread="successor", error=error)
    assert note.read_bytes() == before


def test_live_child_version_only_refusals_and_tentative_progress(tmp_path, assignment):
    child = assignment | dict(caller="worker", role="writer", assignment="patch")
    proof = child | dict(host="host-thread", authorized=True)
    receipt = _invoke(
        tmp_path,
        "bind",
        "--format",
        "json",
        data=proof | dict(name="Patch", brief=PRIVATE, completion="ship", tags=["active"]),
    )
    pair = {key: receipt[key] for key in ("generation", "revision")}
    changes = dict(
        instruction="Review only",
        rationale="permission withdrawn",
        completion="diff verified",
        next_action="check diff",
    )
    apply = proof | pair | {"correction": changes}
    (note,) = (tmp_path / ".git/devkit-context").glob("*.json")
    initial = note.read_bytes()
    baseline = _invoke(tmp_path, "refresh", "--format", "json", thread="worker")
    assert baseline["brief"] == PRIVATE and baseline["completion"] == "ship"
    for data, error in [
        (apply | {"scope": "other"}, "CONTEXT_UNVERIFIED"),
        (apply | {"correction": {"instruction": PRIVATE}}, "ARGUMENT_INVALID"),
        (apply | {"changes": {}}, "ARGUMENT_INVALID"),
    ]:
        _invoke(tmp_path, "correct", "--format", "json", data=data, error=error)
        assert note.read_bytes() == initial
    assert (
        _invoke(tmp_path, "correct", "--preview", data=proof)
        == f"[CONTEXT: correct generation={pair['generation']} revision=0]\n"
    )
    assert note.read_bytes() == initial
    updated = _invoke(tmp_path, "correct", "--format", "json", data=apply)
    assert updated == pair | {"revision": 1}
    checkpoint = child | updated | {"confirmed": True}
    _invoke(
        tmp_path,
        "checkpoint",
        thread="worker",
        data=checkpoint | {"changes": {"correction": changes}},
        error="ARGUMENT_INVALID",
    )
    local = dict(
        instruction=PRIVATE,
        rationale="old",
        next_action="publish",
        progress="local test passed",
        evidence=["private-link"],
    )
    _invoke(tmp_path, "checkpoint", thread="worker", data=checkpoint | {"changes": local})
    for args in ((), ("--tag", "active"), ("--confirm",)):
        view = _invoke(
            tmp_path, "refresh", *args, "--format", "json", thread="worker", data=child | {"confirmed": True}
        )
        if "--tag" in args:
            (view,) = view["contexts"]
            assert "progress" not in view
        else:
            assert (view["progress"], view["progress_status"]) == ("local test passed", "unverified")
        assert changes.items() <= view.items() and view["direction_source"] == "host"
        assert view["brief"] == "Review only" and "evidence" not in view and PRIVATE not in str(view)
    assert _invoke(tmp_path, "refresh", "--evidence", "--format", "json", thread="worker")["evidence"] == [
        "private-link"
    ]
    note.chmod(0o644)
    before = note.read_bytes()
    _invoke(tmp_path, "correct", "--preview", data=proof, error="CONTEXT_UNAVAILABLE")
    _invoke(tmp_path, "correct", data=apply, error="CONTEXT_UNAVAILABLE")
    assert note.read_bytes() == before
