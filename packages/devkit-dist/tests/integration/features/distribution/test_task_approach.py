"""The public project API and a fresh CLI process must agree on task evidence."""

import json
import subprocess
import sys
from dataclasses import asdict

import pytest
from devkit.advisory import AdvisoryError
from devkit_dist.features.project import ResolveTaskApproach

SHARED = ".devkit/config.toml"
INVALID = "ARGUMENT_INVALID"
UNRESOLVED = "TASK_APPROACH_UNRESOLVED"
ORIGINAL = {"task_id": "a7", "approach": "sdd", "origin": "default"}
ACTIVE = {"mode": "continue", "task_id": "a7", "state": "active", "evidence": [ORIGINAL]}


def _snapshot(root):
    return {p.relative_to(root): p.read_bytes() if p.is_file() else None for p in root.rglob("*")}


def _invoke(root, request, code=None):
    before = _snapshot(root)
    resolver = ResolveTaskApproach()
    if code:
        with pytest.raises(AdvisoryError) as error:
            resolver.execute(root, request)
        assert error.value.code == code
        expected = {"error": error.value.to_dict()}
    else:
        expected = asdict(resolver.execute(root, request))
    assert _snapshot(root) == before

    raw = json.dumps(request).encode() if isinstance(request, dict) else request
    run = subprocess.run(
        [
            sys.executable,
            "-m",
            "devkit_dist",
            "config",
            "task-approach",
            "--workspace-root",
            str(root),
            "--format",
            "json",
            "--strict",
        ],
        input=raw,
        capture_output=True,
    )
    assert run.returncode == (2 if code else 0), run
    assert run.stderr == b""
    assert json.loads(run.stdout) == expected
    assert _snapshot(root) == before
    assert b"private-input" not in run.stdout
    return expected


def _configure(root, approach):
    (root / ".devkit").mkdir(parents=True, exist_ok=True)
    (root / SHARED).write_text(f'[development]\napproach = "{approach}"\n')


@pytest.mark.parametrize("shared", [None, "sdd", "adaptive-dev"])
@pytest.mark.parametrize("entry", [None, "/spec", "/adaptive-dev"])
def test_intake(tmp_path, shared, entry):
    if shared:
        _configure(tmp_path, shared)
    request = {"mode": "new", "task_id": "A_1." + "-" * 124}
    if entry:
        request["entry"] = entry
    project = {"approach": shared or "sdd", "source": SHARED if shared else "default"}
    assert _invoke(tmp_path, request) == {
        "project": project,
        "task": {
            "task_id": request["task_id"],
            "approach": {"/spec": "sdd", "/adaptive-dev": "adaptive-dev", None: project["approach"]}[entry],
            "origin": entry or project["source"],
        },
    }


def test_delegate_and_resume_independent_tasks(tmp_path):
    first = _invoke(tmp_path, {"mode": "new", "task_id": "a"})["task"]
    second = _invoke(tmp_path, {"mode": "new", "task_id": "b", "entry": "/adaptive-dev"})["task"]
    other = tmp_path / "delegate"
    _configure(other, "sdd")
    _configure(tmp_path, "adaptive-dev")
    for root, policy in [(other, "sdd"), (tmp_path, "adaptive-dev")]:
        for task in (second, first):
            request = {**ACTIVE, "task_id": task["task_id"], "evidence": [task, task]}
            assert _invoke(root, request) == {"project": {"approach": policy, "source": SHARED}, "task": task}
    assert _invoke(tmp_path, {"mode": "new", "task_id": "c"})["task"] == {
        "task_id": "c",
        "approach": "adaptive-dev",
        "origin": SHARED,
    }


@pytest.mark.parametrize(
    "changes",
    [
        {"task_id": "other"},
        {"entry": "/spec"},
        {"entry": "/adaptive-dev"},
        {"state": "finished"},
        {"state": "unknown"},
        {"evidence": []},
        {"evidence": [ORIGINAL, {**ORIGINAL, "origin": "/spec"}]},
        {"evidence": [ORIGINAL, {**ORIGINAL, "task_id": "other"}]},
    ],
)
def test_unresolved(tmp_path, changes):
    error = _invoke(tmp_path, {**ACTIVE, **changes}, UNRESOLVED)["error"]
    assert "fresh task ID" in error["advisory"]["fix"]
    assert _invoke(tmp_path, ACTIVE)["task"] == ORIGINAL


@pytest.mark.parametrize("missing", ["task_id", "state", "evidence"])
def test_missing_continuation_fields(tmp_path, missing):
    _invoke(tmp_path, {key: value for key, value in ACTIVE.items() if key != missing}, UNRESOLVED)


@pytest.mark.parametrize("origin", ["legacy-record", "legacy-confirmed"])
@pytest.mark.parametrize("approach", ["sdd", "adaptive-dev"])
def test_legacy_continuation(tmp_path, origin, approach):
    task = {**ORIGINAL, "origin": origin, "approach": approach}
    opposite = {**task, "approach": "adaptive-dev" if approach == "sdd" else "sdd"}
    _invoke(tmp_path, {**ACTIVE, "evidence": [task, opposite]}, UNRESOLVED)
    recovered = _invoke(tmp_path, {**ACTIVE, "evidence": [task]})["task"]
    assert _invoke(tmp_path, {**ACTIVE, "evidence": [recovered]})["task"] == task


@pytest.mark.parametrize("local", [False, True])
def test_policy_errors_precede_all_task_input(tmp_path, local):
    _configure(tmp_path, "sdd" if local else "unknown")
    if local:
        (tmp_path / ".devkit/config.local.toml").write_text("[development]\n")
    for request in ({"mode": "new", "task_id": "a7", "entry": "/adaptive-dev"}, ACTIVE, b"private-input"):
        _invoke(tmp_path, request, "CONFIG_LOCAL_KEY_FORBIDDEN" if local else "DEVELOPMENT_CONFIG_INVALID")


@pytest.mark.parametrize(
    "request_data",
    [
        b"private-input",
        b"\xff",
        b"{}{}",
        b"[]",
        b'{"mode":"new","mode":"new","task_id":"a"}',
        b'{"mode":"continue","evidence":[{"task_id":"a","approach":"sdd","origin":"default","origin":"default"}]}',
        {},
        {"mode": "resume"},
        {"mode": "new"},
        {"mode": "new", "task_id": "a", "state": "active"},
        {"mode": "new", "task_id": "a", "evidence": []},
        {**ACTIVE, "unknown": True},
        {**ACTIVE, "task_id": ""},
        {**ACTIVE, "task_id": "a" * 129},
        {**ACTIVE, "task_id": "한"},
        {**ACTIVE, "task_id": None},
        {**ACTIVE, "entry": []},
        {**ACTIVE, "entry": None},
        {**ACTIVE, "state": "done"},
        {**ACTIVE, "evidence": {}},
        {**ACTIVE, "evidence": [{"task_id": "a7"}]},
        {**ACTIVE, "evidence": [{**ORIGINAL, "extra": True}]},
        {**ACTIVE, "evidence": [{**ORIGINAL, "origin": "/adaptive-dev"}]},
        {**ACTIVE, "evidence": [{**ORIGINAL, "approach": "adaptive-dev"}]},
        {**ACTIVE, "evidence": [{**ORIGINAL, "origin": "private-input"}]},
        {**ACTIVE, "state": "finished", "entry": "/spec", "evidence": [ORIGINAL, {**ORIGINAL, "approach": True}]},
    ],
)
def test_malformed_before_continuity(tmp_path, request_data):
    _invoke(tmp_path, request_data, INVALID)


@pytest.mark.parametrize(
    ("request_data", "message"),
    [
        (b'{"mode":"new","mode":"new","task_id":"a"}', "Task request contains a duplicate JSON field"),
        ('{"mode":"new","task_id":"a"}'.encode("utf-16"), "Supply one UTF-8 JSON object for task resolution"),
        ('{"mode":"new","task_id":"a"}'.encode("utf-8-sig"), "Supply one UTF-8 JSON object for task resolution"),
        (b"private-input", "Supply one UTF-8 JSON object for task resolution"),
        (b"[" * 200_000, "Supply one UTF-8 JSON object for task resolution"),
    ],
    ids=["duplicate-field", "utf-16", "byte-order-mark", "not-json", "nested-too-deep"],
)
def test_unreadable_request_message(tmp_path, request_data, message):
    assert message in json.dumps(_invoke(tmp_path, request_data, INVALID))
