"""Exercise the note protocol independently of Git and filesystem permissions."""

import json
from contextlib import contextmanager, nullcontext
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace
from uuid import UUID

import pytest
from devkit_core.base.errors import ArgumentError
from devkit_dist.features.project.models.task_approach import TaskApproachUnresolvedError
from devkit_dist.features.project.models.working_context import ContextStaleError, ContextUnverifiedError
from devkit_dist.features.project.repositories.working_context import ContextUnavailableError
from devkit_dist.features.project.usecases import task_approach, working_context

TASK = {"task_id": "build", "approach": "sdd", "origin": "default"}
ACTIVE = {"mode": "continue", "task_id": "build", "state": "active", "evidence": [TASK]}
BRIEF = {"name": "Code", "completion": "Tests pass", "brief": "private-brief"}
CORRECTION = {"instruction": "Leave the index alone", "rationale": "Shared index", "next_action": "Inspect the diff"}


class Slot:
    """One slot with detached reads and explicit writer exclusion."""

    project = "/project/.git"

    def __init__(self):
        self.record = None
        self.writing = False
        self.locks = 0
        self.writes = 0

    @contextmanager
    def locked(self, *, create=False):
        assert not self.writing
        self.locks += 1
        self.writing = True
        try:
            yield
        finally:
            self.writing = False

    def membership(self, **kwargs):
        return nullcontext()

    def held(self, caller):
        return False

    def release(self, caller):
        assert self.writing

    def records(self, *, validate):
        return [self.read(validate=validate)] if self.record else []

    def read(self, *, validate=None):
        if self.record and validate:
            validate(self.record)
        return deepcopy(self.record)

    def write(self, record):
        assert self.writing
        self.writes += 1
        self.record = deepcopy(record)

    def remove(self):
        assert self.writing
        self.record = None


@pytest.fixture
def slot(monkeypatch):
    slot = Slot()
    monkeypatch.setattr(working_context, "ContextStore", lambda *args: slot)
    return slot


@pytest.fixture
def defaults(monkeypatch):
    values = {"development": {"approach": "sdd"}}
    config = SimpleNamespace(values=values, sources={"development.approach": ".devkit/config.toml"})
    monkeypatch.setattr(task_approach, "read_effective_config", lambda root: config)
    return values["development"]


@pytest.fixture
def invoke(monkeypatch, slot, defaults):
    tmp_path = Path("/project")

    def run(operation, actor="lead", *, omit=(), **changes):
        flags = ("confirm", "preview", "detail", "evidence", "offset")
        options = {key: changes.pop(key) for key in flags if key in changes}
        data = {"task_context": ACTIVE, "request": "R", "assignment": "a", "confirmed": True}
        if operation == "bind" and "shared" not in changes:
            data.update(BRIEF)
        if operation == "retire":
            data.update(stopped=True)
        data.update(changes)
        for key in omit:
            data.pop(key)
        if actor is None:
            monkeypatch.delenv("CODEX_THREAD_ID", raising=False)
        else:
            monkeypatch.setenv("CODEX_THREAD_ID", actor)
        return working_context.WorkingContext().execute(tmp_path, operation, json.dumps(data).encode(), **options)

    return run


def _version(result):
    return {key: result[key] for key in ("generation", "revision")}


@pytest.mark.parametrize("task", [TASK, {**TASK, "approach": "adaptive-dev", "origin": "/adaptive-dev"}])
def test_original_evidence_survives_a_new_default(defaults, invoke, slot, task):
    defaults["approach"] = task["approach"]
    context = {**ACTIVE, "evidence": [task, task]}
    receipt = invoke("bind", task_context=context)
    assert receipt == {"assignment": "a", "generation": receipt["generation"], "revision": 0}
    assert UUID(receipt["generation"]).version == 4
    assert slot.record["task"] == task
    opposite = "adaptive-dev" if task == TASK else "sdd"
    defaults["approach"] = opposite
    before = slot.read()
    for _ in range(2):
        view = invoke("refresh", confirm=True, task_context=context)
        assert {**receipt, **task, **BRIEF, "request": "R"}.items() <= view.items()
        assert not view.keys() & {"project", "worktree", "host", "caller", "role", "scope"}
    assert slot.record == before and slot.locks == 1


@pytest.mark.parametrize("change", [{"state": "finished"}, {"evidence": []}, {"entry": "/spec"}, {"task_id": "other"}])
def test_only_active_continuations_can_bind(invoke, slot, change):
    with pytest.raises(TaskApproachUnresolvedError):
        invoke("bind", task_context={**ACTIVE, **change})
    assert slot.locks == 0


def test_no_implicit_intake_ambiguous_flags_or_partial_version(invoke, slot):
    for changes in ({"task_context": {"mode": "new", "task_id": "build"}}, {"unexpected": True}, {"preview": True}):
        with pytest.raises(ArgumentError):
            invoke("bind", **changes)
    assert slot.locks == 0
    version = _version(invoke("bind"))
    with pytest.raises(ContextStaleError):
        invoke("bind")
    with pytest.raises(ContextUnverifiedError):
        invoke("checkpoint", generation=version["generation"], changes=CORRECTION)
    with pytest.raises(ArgumentError):
        invoke("retire", generation=version["generation"], revision=False)
    with pytest.raises(ContextUnverifiedError):
        invoke("retire", **version, stopped=1)
    assert slot.record["revision"] == 0 and slot.locks == 2


@pytest.mark.parametrize(
    "change",
    [
        {"actor": None},
        {"actor": "sibling"},
        {"confirmed": 1},
        {"assignment": "b"},
        {"request": "other"},
        {"task_context": {**ACTIVE, "evidence": [{**TASK, "origin": "/spec"}]}},
    ],
)
def test_any_mismatch_withholds_private_content(invoke, slot, change):
    invoke("bind")
    with pytest.raises(ContextUnverifiedError) as error:
        invoke("refresh", confirm=True, **change)
    assert "private-brief" not in json.dumps(error.value.to_dict())
    assert slot.locks == 1


def test_bare_refresh_without_thread_never_parses_or_looks_up_a_note(monkeypatch):
    monkeypatch.delenv("CODEX_THREAD_ID", raising=False)
    monkeypatch.setattr(working_context, "ContextStore", lambda *args: pytest.fail("lookup"))
    with pytest.raises(ContextUnverifiedError):
        working_context.WorkingContext().execute(Path("/project"), "refresh", b"not json", evidence=True)


@pytest.mark.parametrize(
    "raw",
    [b"\xff", b"[]", b"{}{}", b'{"private": NaN}', b'{"private":1,"private":2}', b'{"task_context":{"x":1,"x":2}}'],
)
def test_malformed_json_yields_no_payload(raw, monkeypatch):
    monkeypatch.setenv("CODEX_THREAD_ID", "lead")
    with pytest.raises(ArgumentError) as error:
        working_context.WorkingContext().execute(Path("/project"), "bind", raw)
    assert "private" not in json.dumps(error.value.to_dict())


@pytest.mark.parametrize(
    "field", ["caller", "role", "scope", "host", "authorized", "previous_caller", "worktree", "project"]
)
def test_only_the_environment_and_git_can_supply_identity(invoke, slot, field):
    version = _version(invoke("bind"))
    for operation, options in [
        ("bind", {}),
        ("refresh", {"confirm": True}),
        ("checkpoint", {**version, "changes": CORRECTION}),
        ("bind", {**version, "shared": True}),
        ("retire", version),
    ]:
        with pytest.raises(ArgumentError):
            invoke(operation, **options, **{field: "lead"})
    assert slot.locks == 1


@pytest.mark.contract("CAP-DIST-working-context#correction")
def test_corrections_replace_the_obsolete_action_and_links_are_opt_in(invoke, slot):
    version = _version(invoke("bind"))
    initial = {"next_action": "Stage changes", "pending": "Who commits?", "evidence": ["src/file.py"]}
    first = invoke("checkpoint", **version, changes=initial)
    assert first == {**version, "revision": 1}
    second = invoke("checkpoint", **first, changes=CORRECTION)
    assert second == {**version, "revision": 2}
    view = invoke("refresh", confirm=True)
    assert {**second, **CORRECTION}.items() <= view.items()
    assert "brief" not in view and view["completion_status"] == "reconfirm"
    assert not view.keys() & {"pending", "evidence", "completion"}
    assert slot.record["brief"] == BRIEF["brief"]
    assert invoke("refresh", confirm=True, evidence=True)["evidence"] == ["src/file.py"]
    assert slot.locks == 3


def test_host_checkpoint_supersedes_brief_completion_and_pending(invoke):
    version = _version(invoke("bind", brief="Stage changes", completion="Index ready"))
    decisions = {"pending": "Which files to stage?", "outstanding": "Wait for staging"}
    current = invoke("checkpoint", **version, changes=decisions)
    with pytest.raises(ArgumentError) as error:
        invoke("checkpoint", **current, changes=CORRECTION)
    assert error.value.fix and "outstanding" in error.value.fix and "null" in error.value.fix
    invoke("checkpoint", **current, changes={**CORRECTION, "outstanding": None})
    for options in ({}, {"confirm": True}, {"detail": True}, {"evidence": True}):
        view = invoke("refresh", **options)
        assert view["instruction"] == CORRECTION["instruction"]
        if options.get("detail") or options.get("evidence"):
            assert view["brief"] == CORRECTION["instruction"]
        else:
            assert "brief" not in view
        assert view["completion_status"] == "reconfirm"
        assert not view.keys() & {"completion", "pending", "outstanding"}


@pytest.mark.parametrize(
    "changes",
    [
        {},
        {"instruction": "Do something else"},
        {"rationale": "Why"},
        {"instruction": "Stop", "rationale": "Why"},
        {"scope": "tests/"},
        {"evidence": "file"},
        {"evidence": ["file", " "]},
        {"progress": "\ud800"},
        {"next_action": " "},
        {"pending": []},
        {"progress": None},
        {"evidence": None},
        {"next_action": None},
    ],
)
def test_no_partial_correction_or_rebinding(invoke, slot, changes):
    with pytest.raises(ArgumentError):
        invoke("bind", changes=changes)
    assert slot.record is None and slot.writes == 0
    version = _version(invoke("bind"))
    before = slot.read()
    with pytest.raises(ArgumentError):
        invoke("checkpoint", **version, changes=changes)
    assert slot.record == before


@pytest.mark.parametrize("resolved", ["pending", "outstanding"])
def test_host_can_resolve_one_decision_without_changing_the_other(invoke, resolved):
    version = _version(invoke("bind"))
    decisions = {"pending": "Review scope?", "outstanding": "Waiting on review"}
    first = invoke("checkpoint", **version, changes=decisions)
    second = invoke("checkpoint", **first, changes={**CORRECTION, **decisions})
    invoke("checkpoint", **second, changes={resolved: None})
    view = invoke("refresh", confirm=True)
    assert resolved not in view
    del decisions[resolved]
    assert {**CORRECTION, **decisions}.items() <= view.items()


def test_minimal_checkpoint_requires_independent_proof_and_current_version(invoke, slot):
    receipt = invoke("bind")
    changes = {"progress": "validated"}
    version = _version(receipt)
    for key in ("task_context", "request", "assignment", "confirmed", "generation", "revision", "changes"):
        with pytest.raises(ContextUnverifiedError) as error:
            invoke("checkpoint", **version, omit=(key,), changes=changes)
        assert key in str(error.value)
    for invalid in ({"state": "finished"}, {"evidence": []}, {"task_id": "other"}):
        with pytest.raises(TaskApproachUnresolvedError):
            invoke("checkpoint", **version, task_context=ACTIVE | invalid, changes=changes)
    with pytest.raises(ArgumentError):
        invoke("checkpoint", **version, omit=("assignment",), name="Code", changes=changes)
    assert slot.locks == 1
    current = invoke("checkpoint", **version, changes=changes)
    assert current == {**version, "revision": 1}
    with pytest.raises(ContextStaleError):
        invoke("checkpoint", **version, changes={"progress": "late"})
    assert slot.record["fields"] == changes


@pytest.mark.parametrize("actor", [None, "  ", "other"])
def test_missing_or_mismatched_thread_cannot_use_an_existing_receipt(invoke, slot, actor):
    version = _version(invoke("bind"))
    before = slot.read()
    for operation, options in [
        ("refresh", {}),
        ("refresh", {"confirm": True}),
        ("checkpoint", {**version, "changes": CORRECTION}),
        ("bind", {**version, "shared": True}),
        ("retire", {"preview": True}),
        ("retire", version),
    ]:
        with pytest.raises(ContextUnverifiedError):
            invoke(operation, actor, **options)
        assert slot.record == before


def test_retirement_requires_a_stopped_assignment_and_current_version(invoke, slot):
    version = _version(invoke("bind"))
    for change in ({"stopped": False}, {"confirmed": False}):
        with pytest.raises(ContextUnverifiedError):
            invoke("retire", preview=True, **change)
    preview = invoke("retire", preview=True)
    assert preview == version and slot.locks == 1
    updated = invoke("checkpoint", **version, changes=CORRECTION)
    with pytest.raises(ContextStaleError):
        invoke("retire", **preview)
    assert invoke("retire", preview=True) == updated
    assert invoke("retire", **updated) == {"retired": True}
    with pytest.raises(ContextUnverifiedError):
        invoke("refresh", confirm=True)
    with pytest.raises(ContextStaleError):
        invoke("checkpoint", **updated, changes=CORRECTION)
    receipt = invoke("bind")
    assert receipt["generation"] != version["generation"] and receipt["revision"] == 0
    with pytest.raises(ContextStaleError):
        invoke("checkpoint", **version, changes=CORRECTION)


@pytest.mark.parametrize(
    "corruption",
    [
        {"version": True},
        {"version": 3},
        {"version": 1},
        {"tags": ["same", "same"]},
        {"revision": False},
        {"revision": -1},
        {"generation": "bad"},
        {"extra": "value"},
        {"host": "agent"},
        {"brief": " "},
        {"task": {**TASK, "origin": "invented"}},
        {"fields": {"outstanding": False}},
        {"fields": {"pending": None}},
        {"fields": {"instruction": "Stop"}},
        {"fields": {"evidence": [False]}},
    ],
)
def test_every_read_including_preview_checks_the_record(invoke, slot, corruption):
    version = _version(invoke("bind"))
    slot.record.update(corruption)
    before = slot.read()
    for operation, options in [
        ("bind", {}),
        ("refresh", {"confirm": True}),
        ("checkpoint", {**version, "changes": CORRECTION}),
        ("retire", {"preview": True}),
        ("bind", {"shared": True, **version}),
        ("retire", version),
    ]:
        with pytest.raises(ContextUnavailableError) as error:
            invoke(operation, **options)
        assert "private-brief" not in json.dumps(error.value.to_dict())
        assert slot.record == before


def test_multiple_host_names_and_tasks_are_independent(invoke, slot, monkeypatch):
    previous = {"assignment": "first"}
    invoke("bind", **previous)
    first = slot.read()
    slot.record = None
    monkeypatch.setattr(slot, "records", lambda *, validate: [first])
    current = dict(previous, assignment="second")
    with pytest.raises(ContextUnverifiedError):
        invoke("bind", **current)
    with pytest.raises(ContextUnverifiedError):
        invoke("bind", assignment=BRIEF["name"], omit=("name",))
    for tags in (None, [" "], [1], ["a", "a"]):
        with pytest.raises(ArgumentError):
            invoke("bind", **current, name="search", tags=tags)
    assert slot.record is None
    assert invoke("bind", **current, name="search", tags=["research"])["revision"] == 0


@pytest.mark.parametrize(
    "conflict",
    [
        {"name": "other", "request": "different"},
        {"name": "other", "task": {**TASK, "origin": "/spec"}},
        {"worktree": "/other"},
    ],
)
def test_native_discovery_checks_membership_before_filtering(monkeypatch, invoke, slot, conflict):
    invoke("bind")
    original = slot.read()
    other = original | {"assignment": "b", **conflict}
    monkeypatch.setattr(slot, "records", lambda *, validate: [original, other])
    with pytest.raises(ContextUnverifiedError):
        working_context.WorkingContext().execute(Path("/project"), "refresh", b"", name="Code")


@pytest.mark.parametrize("version", [1, 2])
def test_existing_host_notes_keep_their_read_restrictions(invoke, slot, version):
    receipt = invoke("bind", assignment="host")
    slot.record.update(version=version, scope="src/")
    if version == 1:
        del slot.record["tags"]
        with pytest.raises(ContextUnverifiedError):
            invoke("refresh")
    else:
        assert invoke("refresh")["brief"] == BRIEF["brief"]
    before = slot.read()
    assert invoke("refresh", assignment="host", confirm=True)["brief"] == BRIEF["brief"]
    assert slot.record == before
    invoke("checkpoint", **receipt, changes=CORRECTION)
    assert slot.record["scope"] == "src/" and slot.record["version"] == version
    if version == 1:
        with pytest.raises(ContextUnverifiedError):
            invoke("refresh")


@pytest.mark.parametrize("name", [None, " ", 0, []])
def test_explicit_name_must_be_nonblank(invoke, slot, name):
    with pytest.raises(ArgumentError):
        invoke("bind", name=name)
    assert slot.record is None and slot.writes == 0


@pytest.mark.contract("CAP-DIST-working-context#binding")
def test_bind_captures_initial_fields_once(invoke, slot):
    changes = {"progress": "read", "next_action": "check", "pending": None, "evidence": ["src/file.py"]}
    receipt = invoke("bind", omit=("name",), changes=changes)
    assert slot.writes == 1 and receipt["revision"] == 0
    assert slot.record["version"] == 2 and "changes" not in slot.record
    view = invoke("refresh", evidence=True)
    assert view["name"] == receipt["assignment"]
    assert "pending" not in view
    assert {k: v for k, v in changes.items() if v is not None}.items() <= view.items()
    with pytest.raises(ArgumentError):
        invoke("bind", **receipt, shared=True, changes=changes)
    assert slot.writes == 1


@pytest.mark.contract("CAP-DIST-working-context#correction")
def test_correction_replaces_the_entire_snapshot(invoke):
    old = dict(CORRECTION, instruction="Leave the index alone and run all tests", pending="Review docs?")
    initial = invoke("bind", changes=old)
    assert invoke("refresh")["instruction"] == old["instruction"]
    current = dict(
        instruction="Leave the index alone and run focused tests",
        rationale="Shared index and limited test time",
        pending=old["pending"],
        next_action="Run parser tests",
    )
    invoke("checkpoint", **initial, changes=current)
    summary = invoke("refresh")
    assert current.items() <= summary.items()
    assert "all tests" not in str(summary) and CORRECTION["next_action"] not in str(summary)
