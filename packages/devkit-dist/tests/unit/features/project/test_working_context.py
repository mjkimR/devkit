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
HOST = {"host": "lead", "authorized": True}
CALLER = {"caller": "agent", "role": "writer", "scope": "src/"}
BRIEF = {"name": "Code", "completion": "Tests pass", "brief": "private-brief"}
CORRECTION = {"instruction": "Leave the index alone", "rationale": "Shared index", "next_action": "Inspect the diff"}
DERIVED = ("project", "worktree", "caller", "role", "scope")


class Slot:
    """One slot with detached reads and explicit writer exclusion."""

    project = "/project/.git"

    def __init__(self):
        self.record = None
        self.writing = False
        self.locks = 0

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
    common = {"project": str(tmp_path / ".git"), "worktree": str(tmp_path.resolve()), "request": "R", "assignment": "a"}

    def run(operation, actor="lead", *, omit=(), **changes):
        flags = ("confirm", "preview", "detail", "evidence", "replace", "offset")
        options = {key: changes.pop(key) for key in flags if key in changes}
        data = {**common, "task_context": ACTIVE}
        if operation == "correct":
            data.update(**HOST, **CALLER)
        elif operation in ("bind", "retire"):
            data.update(HOST)
            if operation == "retire" or options.get("replace"):
                data.update(previous_caller="agent", stopped=True)
            if operation == "bind" and not options.get("preview"):
                data.update({**CALLER, **BRIEF})
        else:
            data.update(**CALLER, confirmed=True)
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
        view = invoke("refresh", "agent", confirm=True, task_context=context)
        assert {**receipt, **task, **BRIEF, "role": "writer", "scope": "src/", "request": "R"}.items() <= view.items()
        assert not view.keys() & {"project", "worktree", "host", "caller"}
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
        invoke("checkpoint", "agent", generation=version["generation"], changes=CORRECTION)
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
        {"caller": "sibling", "actor": "sibling"},
        {"role": "reader"},
        {"scope": "tests/"},
        {"project": "another"},
        {"assignment": "b"},
        {"worktree": "other"},
        {"request": "other"},
        {"task_context": {**ACTIVE, "evidence": [{**TASK, "origin": "/spec"}]}},
    ],
)
def test_any_mismatch_withholds_private_content(invoke, slot, change):
    invoke("bind")
    with pytest.raises(ContextUnverifiedError) as error:
        invoke("refresh", **{"actor": "agent", "confirm": True, **change})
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
def test_malformed_json_yields_no_payload(raw):
    with pytest.raises(ArgumentError) as error:
        working_context.WorkingContext().execute(Path("/project"), "bind", raw)
    assert "private" not in json.dumps(error.value.to_dict())


@pytest.mark.parametrize(
    "change",
    [
        {"actor": "agent"},
        {"host": "someone-else"},
        {"authorized": 1},
        {"assignment": "host"},
        {"role": "host"},
        {"caller": "lead"},
        {"role": "reviewer"},
    ],
)
def test_independent_host_and_recipient(invoke, slot, change):
    with pytest.raises(ContextUnverifiedError):
        invoke("bind", **change)
    assert slot.locks == 0


@pytest.mark.contract("CAP-DIST-working-context#correction")
def test_corrections_replace_the_obsolete_action_and_links_are_opt_in(invoke, slot):
    version = _version(invoke("bind"))
    initial = {"next_action": "Stage changes", "pending": "Who commits?", "evidence": ["src/file.py"]}
    first = invoke("checkpoint", "agent", **version, changes=initial)
    assert first == {**version, "revision": 1}
    second = invoke("checkpoint", "agent", **first, changes=CORRECTION)
    assert second == {**version, "revision": 2}
    view = invoke("refresh", "agent", confirm=True)
    assert {**second, **CORRECTION}.items() <= view.items()
    assert view["brief"] == CORRECTION["instruction"] and view["completion_status"] == "reconfirm"
    assert not view.keys() & {"pending", "evidence", "completion"}
    assert slot.record["brief"] == BRIEF["brief"]
    assert invoke("refresh", "agent", confirm=True, evidence=True)["evidence"] == ["src/file.py"]
    assert slot.locks == 3


def test_host_checkpoint_supersedes_brief_completion_and_pending(invoke):
    host = {"assignment": "host", "caller": "lead", "role": "host"}
    version = _version(invoke("bind", **host, brief="Stage changes", completion="Index ready"))
    decisions = {"pending": "Which files to stage?", "outstanding": "Wait for staging"}
    current = invoke("checkpoint", **host, **version, changes=decisions)
    with pytest.raises(ArgumentError) as error:
        invoke("checkpoint", **host, **current, changes=CORRECTION)
    assert error.value.fix and "outstanding" in error.value.fix and "null" in error.value.fix
    invoke("checkpoint", **host, **current, changes={**CORRECTION, "outstanding": None})
    for options in ({}, {"confirm": True}, {"detail": True}, {"evidence": True}):
        view = invoke("refresh", **options, **host)
        assert view["brief"] == CORRECTION["instruction"]
        assert view["completion_status"] == "reconfirm"
        assert not view.keys() & {"completion", "pending", "outstanding"}


@pytest.mark.parametrize("change", [{"brief": "Review only"}, {"completion": "Report findings"}])
def test_replacement_drops_old_direction_but_keeps_progress(invoke, change):
    version = _version(invoke("bind", brief="Edit README"))
    private = {"progress": "Inspected", "evidence": ["README.md"]}
    changes = {**private, **CORRECTION, "pending": "Which edits?"}
    current = invoke("checkpoint", "agent", **version, changes=changes)
    invoke("bind", replace=True, **current, caller="new", **change)
    view = invoke("refresh", "new", caller="new", confirm=True, evidence=True)
    assert not view.keys() & (CORRECTION.keys() | {"pending"})
    assert change.items() <= view.items()
    assert private.items() <= view.items()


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
    version = _version(invoke("bind"))
    before = slot.read()
    with pytest.raises(ArgumentError):
        invoke("checkpoint", "agent", **version, changes=changes)
    assert slot.record == before


def test_only_the_host_can_record_outstanding_assignments(invoke):
    host = {"assignment": "host", "caller": "lead", "role": "host"}
    version = _version(invoke("bind", **host))
    invoke("checkpoint", **host, **version, changes={"outstanding": "Waiting on code review"})
    assert invoke("refresh", confirm=True, **host)["outstanding"] == "Waiting on code review"
    with pytest.raises(ContextUnverifiedError):
        invoke("checkpoint", "agent", **version, changes={"outstanding": "No more work"})


@pytest.mark.parametrize("resolved", ["pending", "outstanding"])
def test_host_can_resolve_one_decision_without_changing_the_other(invoke, resolved):
    host = {"assignment": "host", "caller": "lead", "role": "host"}
    version = _version(invoke("bind", **host))
    decisions = {"pending": "Review scope?", "outstanding": "Waiting on review"}
    first = invoke("checkpoint", **host, **version, changes=decisions)
    second = invoke("checkpoint", **host, **first, omit=DERIVED, changes={**CORRECTION, **decisions})
    invoke("checkpoint", **host, **second, omit=DERIVED, changes={resolved: None})
    view = invoke("refresh", confirm=True, **host)
    assert resolved not in view
    del decisions[resolved]
    assert {**CORRECTION, **decisions}.items() <= view.items()


def test_minimal_checkpoint_requires_independent_proof_and_current_version(invoke, slot):
    receipt = invoke("bind")
    changes = {"progress": "validated"}
    version = _version(receipt)
    for key in ("task_context", "request", "assignment", "confirmed", "generation", "revision", "changes"):
        with pytest.raises(ContextUnverifiedError) as error:
            invoke("checkpoint", "agent", **version, omit=(*DERIVED, key), changes=changes)
        assert key in str(error.value)
    for invalid in ({"state": "finished"}, {"evidence": []}, {"task_id": "other"}):
        with pytest.raises(TaskApproachUnresolvedError):
            invoke("checkpoint", "agent", **version, omit=DERIVED, task_context=ACTIVE | invalid, changes=changes)
    with pytest.raises(ArgumentError):
        invoke("checkpoint", "agent", **version, omit=(*DERIVED, "assignment"), name="Code", changes=changes)
    assert slot.locks == 1
    current = invoke("checkpoint", "agent", **version, omit=DERIVED, changes=changes)
    assert current == {**version, "revision": 1}
    with pytest.raises(ContextStaleError):
        invoke("checkpoint", "agent", **version, omit=DERIVED, changes={"progress": "late"})
    assert slot.record["fields"] == changes


@pytest.mark.parametrize(
    "change",
    [
        {"actor": None},
        {"actor": "other"},
        {"caller": "other"},
        {"project": "other"},
        {"worktree": "other"},
        {"role": "host"},
        {"scope": "other"},
        {"request": "other"},
        {"assignment": "other"},
        {"confirmed": False},
        {"task_context": {**ACTIVE, "evidence": [{**TASK, "origin": "/spec"}]}},
    ],
)
def test_checkpoint_rejects_conflicts_even_if_other_fields_are_omitted(invoke, slot, change):
    version = _version(invoke("bind"))
    before = slot.read()
    omit = set(DERIVED) - change.keys()
    with pytest.raises(ContextUnverifiedError):
        invoke("checkpoint", **{"actor": "agent", **change}, **version, omit=omit, changes=CORRECTION)
    assert slot.record == before


@pytest.mark.parametrize("role", ["reader", "writer"])
def test_omitting_permissions_never_grants_extra_access(invoke, slot, role):
    version = _version(invoke("bind", role=role))
    changes = [{"outstanding": "review"}, {"outstanding": None}]
    if role == "reader":
        changes.extend([CORRECTION, {"progress": "read"}, {"pending": None}])
    for change in changes:
        with pytest.raises(ContextUnverifiedError):
            invoke("checkpoint", "agent", **version, omit=DERIVED, changes=change)
    for operation, options in (("refresh", {"confirm": True, "actor": "agent"}), ("correct", {"preview": True})):
        for key in DERIVED:
            with pytest.raises(ContextUnverifiedError):
                invoke(operation, **options, role=role, omit=[key])
    assert slot.record["revision"] == 0


def test_reader_gets_a_brief_but_cannot_write(invoke, slot):
    version = _version(invoke("bind", role="reader"))
    assert invoke("refresh", "agent", confirm=True, role="reader")["brief"] == BRIEF["brief"]
    for role in ("reader", "writer"):
        with pytest.raises(ContextUnverifiedError):
            invoke("checkpoint", "agent", **version, role=role, changes=CORRECTION)
    assert slot.record["revision"] == 0


@pytest.mark.parametrize("operation", ["bind", "retire"])
@pytest.mark.parametrize("role", ["reader", "writer"])
def test_live_child_cannot_confirm_its_own_stop(invoke, slot, role, operation):
    version = _version(invoke("bind", role=role))
    before = slot.read()
    args = {"host": "agent", "actor": "agent", "replace": operation == "bind"}
    with pytest.raises(ContextUnverifiedError):
        invoke(operation, **args, preview=True)
    if operation == "bind":
        args["caller"] = "substitute"
    with pytest.raises(ContextUnverifiedError):
        invoke(operation, **args, **version)
    assert slot.read() == before


@pytest.mark.parametrize("operation", ["bind", "retire"])
def test_preview_and_conditional_apply(invoke, slot, operation):
    version = _version(invoke("bind"))
    replacement = operation == "bind"
    args = {"host": "next-lead", "actor": "next-lead", "replace": replacement}
    for change in ({"previous_caller": "other"}, {"stopped": False}, {"authorized": False}):
        with pytest.raises(ContextUnverifiedError):
            invoke(operation, **args, preview=True, **change)
    preview = invoke(operation, **args, preview=True)
    assert preview == version and slot.locks == 1
    updated = invoke("checkpoint", "agent", **version, changes=CORRECTION)
    before = slot.read()
    with pytest.raises(ContextStaleError):
        invoke(operation, **args, **preview)
    assert slot.record == before
    current = invoke(operation, **args, preview=True)
    assert current == updated
    if replacement:
        receipt = invoke(operation, **args, **current, caller="new-agent", brief="New brief")
        view = invoke("refresh", "new-agent", caller="new-agent", confirm=True)
        assert view["brief"] == "New brief" and not view.keys() & CORRECTION.keys()
    else:
        assert invoke(operation, **args, **current) == {"retired": True}
        with pytest.raises(ContextUnverifiedError):
            invoke("refresh", "agent", confirm=True)
        with pytest.raises(ContextStaleError):
            invoke("checkpoint", "agent", **updated, changes=CORRECTION)
        receipt = invoke("bind")
    assert receipt["generation"] != version["generation"] and receipt["revision"] == 0
    with pytest.raises(ContextStaleError):
        invoke("checkpoint", "agent", **version, changes=CORRECTION)


@pytest.mark.parametrize("change", [{"scope": "src/one"}, {"role": "reader"}])
def test_new_access_discards_all_private_progress(invoke, change):
    version = _version(invoke("bind"))
    current = invoke("checkpoint", "agent", **version, changes={**CORRECTION, "evidence": ["secret-path"]})
    invoke("bind", replace=True, **current, caller="next", **change)
    view = invoke("refresh", "next", caller="next", confirm=True, evidence=True, **change)
    assert not view.keys() & (CORRECTION.keys() | {"evidence"})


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
        {"fields": {"outstanding": "private"}},
        {"fields": {"pending": None}},
        {"fields": {"instruction": "Stop"}},
        {"fields": {"evidence": [False]}},
    ],
)
def test_every_read_including_rebind_and_preview_checks_the_record(invoke, slot, corruption):
    version = _version(invoke("bind"))
    slot.record.update(corruption)
    before = slot.read()
    for operation, options in [
        ("bind", {}),
        ("refresh", {"actor": "agent", "confirm": True}),
        ("checkpoint", {"actor": "agent", **version, "changes": CORRECTION}),
        ("bind", {"preview": True, "replace": True}),
        ("bind", {"replace": True, **version}),
        ("retire", version),
    ]:
        with pytest.raises(ContextUnavailableError) as error:
            invoke(operation, **options)
        assert "private-brief" not in json.dumps(error.value.to_dict())
        assert slot.record == before


def test_multiple_host_names_and_tasks_are_independent(invoke, slot, monkeypatch):
    previous = {"assignment": "first", "caller": "lead", "role": "host"}
    invoke("bind", **previous)
    first = slot.read()
    slot.record = None
    monkeypatch.setattr(slot, "records", lambda *, validate: [first])
    current = dict(previous, assignment="second")
    with pytest.raises(ContextUnverifiedError):
        invoke("bind", **current)
    for tags in (None, [" "], [1], ["a", "a"]):
        with pytest.raises(ArgumentError):
            invoke("bind", **current, name="search", tags=tags)
    assert slot.record is None
    assert invoke("bind", **current, name="search", tags=["research"])["revision"] == 0


@pytest.mark.parametrize(
    "conflict",
    [
        {"role": "writer", "host": "other", "name": "other"},
        {"name": "other", "request": "different"},
        {"name": "other", "task": {**TASK, "origin": "/spec"}},
        {"worktree": "/other"},
    ],
)
def test_native_discovery_checks_membership_before_filtering(monkeypatch, invoke, slot, conflict):
    invoke("bind", caller="lead", role="host")
    original = slot.read()
    other = original | {"assignment": "b", **conflict}
    monkeypatch.setattr(slot, "records", lambda *, validate: [original, other])
    with pytest.raises(ContextUnverifiedError):
        working_context.WorkingContext().execute(Path("/project"), "refresh", b"", name="Code")


DIRECTIVE = {**CORRECTION, "completion": "Report only unstaged changes"}


def test_host_correction_controls_all_views_and_rejects_masked_actions(invoke, slot):
    version = _version(invoke("bind"))
    private = {"progress": "inspected", "evidence": ["src/a"]}
    initial = {**private, "pending": "Which files?", "next_action": "Stage changes"}
    first = invoke("checkpoint", "agent", **version, omit=DERIVED, changes=initial)
    current = invoke("correct", **first, correction=DIRECTIVE)
    assert slot.record["fields"] == private
    before = slot.read()
    with pytest.raises(ContextStaleError):
        invoke("checkpoint", "agent", **first, omit=DERIVED, changes=initial)
    for local in ({"next_action": "Stage"}, {"instruction": "Stage"}, {"rationale": "Why"}, CORRECTION | private):
        with pytest.raises(ArgumentError) as error:
            invoke("checkpoint", "agent", **current, omit=DERIVED, changes=local)
        assert error.value.fix and "Host" in error.value.fix
    assert slot.record == before
    # Older notes might still carry the displaced action and question on disk.
    slot.record["fields"] = initial
    for confirm in (False, True):
        for options in ({}, {"detail": True}, {"evidence": True}):
            view = invoke("refresh", "agent", confirm=confirm, **options)
            assert DIRECTIVE.items() <= view.items()
            assert view["direction_source"] == "host" and "pending" not in view
            assert ("progress" in view) == bool(options)
            assert ("evidence" in view) == ("evidence" in options)
    renewed = invoke("checkpoint", "agent", **current, omit=DERIVED, changes={"pending": "Which diff?"})
    assert invoke("refresh", "agent")["pending"] == "Which diff?"
    invoke("checkpoint", "agent", **renewed, omit=DERIVED, changes={"pending": None})
    assert slot.record["fields"] == private and slot.record["correction"] == DIRECTIVE


@pytest.mark.parametrize(
    "change",
    [
        {"actor": "agent"},
        {"actor": "other", "host": "other"},
        {"authorized": 1},
        {"caller": "sibling"},
        {"role": "reader"},
        {"role": "host"},
        {"scope": "other"},
        {"project": "other"},
        {"assignment": "other"},
        {"worktree": "other"},
        {"request": "other"},
        {"task_context": {**ACTIVE, "evidence": [{**TASK, "origin": "/spec"}]}},
    ],
)
def test_live_correction_checks_the_bound_host_and_exact_child(invoke, slot, change):
    version = _version(invoke("bind"))
    before = deepcopy(slot.record)
    for options in ({"preview": True}, {**version, "correction": DIRECTIVE}):
        with pytest.raises(ContextUnverifiedError) as error:
            invoke("correct", **options, **change)
        assert "private-brief" not in json.dumps(error.value.to_dict())
        assert slot.record == before


@pytest.mark.parametrize(
    "bad", [None, [], CORRECTION, {**DIRECTIVE, "extra": 1}, *({**DIRECTIVE, k: " "} for k in DIRECTIVE)]
)
def test_reject_invalid_host_direction_on_input_and_disk(invoke, slot, bad):
    version = _version(invoke("bind"))
    before = deepcopy(slot.record)
    with pytest.raises(ArgumentError):
        invoke("correct", **version, correction=bad)
    assert slot.record == before
    slot.record["correction"] = bad
    with pytest.raises(ContextUnavailableError):
        invoke("refresh", "agent", confirm=True)


def test_replacement_cannot_silently_supersede_current_direction(invoke, slot):
    original = _version(invoke("bind"))
    pending = invoke("checkpoint", "agent", **original, changes={"progress": "dirty edit"})
    version = invoke("correct", **pending, correction=DIRECTIVE)
    updated = {"caller": "new", "brief": DIRECTIVE["instruction"], "completion": DIRECTIVE["completion"]}
    for change in ({"brief": "Z"}, {"completion": "Z"}, {"brief": "Z", "correction": DIRECTIVE}):
        with pytest.raises(ArgumentError):
            invoke("bind", replace=True, **version, **(updated | change))
        assert slot.record["correction"] == DIRECTIVE
    receipt = invoke("bind", replace=True, **version, **updated)
    assert receipt["generation"] != version["generation"]
    view = invoke("refresh", "new", caller="new", confirm=True, detail=True)
    assert view["progress"] == "dirty edit" and DIRECTIVE.items() <= view.items()
    with pytest.raises(ContextStaleError):
        invoke("checkpoint", "agent", **version, changes={"progress": "late"})
    new = dict(instruction="Z", completion="Z verified", rationale="revised", next_action="check Z")
    current = invoke(
        "bind",
        replace=True,
        previous_caller="new",
        **_version(receipt),
        brief="Z",
        completion="Z verified",
        correction=new,
    )
    view = invoke("refresh", "agent", confirm=True)
    assert new.items() <= view.items() and DIRECTIVE["instruction"] not in str(view)
    invoke("bind", replace=True, **_version(current), scope="src/a", brief="Z only")
    limited = invoke("refresh", "agent", scope="src/a", confirm=True)
    assert limited["brief"] == "Z only" and not {"instruction", "rationale", "progress", "next_action"} & limited.keys()
