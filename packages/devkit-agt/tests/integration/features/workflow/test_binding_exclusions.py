"""Methodology exclusions apply to the anchor before workflow selection or mutation."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from devkit_agt.features.workflow import (
    AnchorInvalidError,
    DefinitionError,
    WorkflowNotBindableError,
    Workspace,
    apply_handoff,
    parse_definition,
    plan_handoff,
    record_answer,
)
from testsupport.workflow import SIMPLE, run_cli, write_config, write_receipt, write_unit

WORKFLOWS = (
    Path(__file__).resolve().parents[6]
    / "packages/devkit-development/src/devkit_spec/bundles/development/bundle/workflows"
)


def _workflow(root: Path, name: str, anchor: str) -> Path:
    path = root / ".devkit/workflows" / f"{name}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    text = SIMPLE.format(id=name, check="anchor-exists")
    path.write_text(text.replace("stages:", f"layout: {{anchor: {anchor}}}\nstages:"))
    return path


@pytest.mark.parametrize("raw", ["null", "[bad]", "{key: value}", "{key: []}", "{key: [null]}", "{'': [x]}"])
def test_invalid_exclusion_is_a_definition_error(raw: str) -> None:
    text = SIMPLE.format(id="test", check="anchor-exists")
    with pytest.raises(DefinitionError, match="binding_exclusions"):
        parse_definition(text.replace("stages:", f"binding_exclusions: {raw}\nstages:"))


@pytest.mark.parametrize(
    ("workflow", "anchor", "status", "extra"),
    [
        ("sdd-proposal", "proposal.md", "queued", "approach: unassigned\n"),
        ("sdd-proposal", "proposal.md", "draft", "approach: unassigned\nworkflow: sdd-proposal\n"),
        ("sdd-proposal", "proposal.md", "queued", "workflow: null\n"),
        ("sdd-spec-feature", "spec.md", "Returned", ""),
        ("sdd-spec-bugfix", "spec.md", "' RETURNED '", "approach: null\n"),
        ("sdd-proposal", "proposal.md", "' QUEUED '", ""),
        ("sdd-spec-feature", "spec.md", "active", "approach: ' Adaptive-Dev '\n"),
        ("sdd-spec-feature", "spec.md", "returned", ""),
        ("sdd-spec-bugfix", "spec.md", "returned", "approach: null\n"),
        ("sdd-spec-feature", "spec.md", "active", "approach: adaptive-dev\n"),
        ("sdd-spec-bugfix", "spec.md", "completed", "approach: adaptive-dev\nworkflow: sdd-spec-bugfix\n"),
    ],
)
def test_sdd_excludes_anchors_before_any_write(
    tmp_path: Path, workflow: str, anchor: str, status: str, extra: str
) -> None:
    path = _workflow(tmp_path, workflow, anchor)
    path.write_bytes((WORKFLOWS / path.name).read_bytes())
    write_config(tmp_path, f'[workflow]\ndefault = "{workflow}"\n')
    unit = write_unit(tmp_path, "existing", anchor, status, extra)
    before = (unit / anchor).read_bytes()
    for command in (
        ("bind", "--workflow", workflow),
        ("bind",),
        ("show",),
        ("next", "--no-lint"),
        ("answer", "--request", "feedback:x", "--action", "accept", "--value", "note"),
        ("return", "--to", "intent"),
        ("handoff", "--workflow", workflow),
        ("envelope", "review"),
    ):
        result = run_cli(*command, "-w", str(tmp_path), "--unit", "existing")
        assert result.exit_code == 2 and "(WORKFLOW_NOT_BINDABLE)" in result.stderr, (command, result.output)
        assert f"existing/{anchor}" in result.stderr and "owning methodology" in result.stderr
        assert list(unit.iterdir()) == [unit / anchor]
        assert (unit / anchor).read_bytes() == before


def test_shadowed_workflow_retains_exclusions_and_other_anchor_stays_independent(tmp_path: Path) -> None:
    managed = ".devkit/managed/development/workflows/sdd-proposal.md"
    (tmp_path / managed).parent.mkdir(parents=True)
    (tmp_path / managed).write_bytes((WORKFLOWS / "sdd-proposal.md").read_bytes())
    write_receipt(tmp_path, [{"kind": "workflow", "id": "sdd-proposal", "entrypoints": [managed]}])
    override = _workflow(tmp_path, "sdd-proposal", "proposal.md")
    _workflow(tmp_path, "another", "proposal.md")
    _workflow(tmp_path, "custom", "ticket.md")
    write_config(tmp_path, '[workflow]\ndefault = "sdd-proposal"\n')
    unit = write_unit(tmp_path, "existing", "proposal.md", "queued", "approach: unassigned\n")
    ws = Workspace(tmp_path)
    doc = ws.definition("sdd-proposal")
    assert doc.path == override
    assert doc.to_dict()["binding_exclusions"]["status"] == ["queued"]
    for workflow in (None, doc.id, str(override), "another"):
        with pytest.raises(WorkflowNotBindableError):
            ws.bind_unit(unit, workflow)
    rejected = run_cli("next", "-w", str(tmp_path), "--unit", "existing", "--format", "json")
    error = json.loads(rejected.stdout)["error"]
    assert rejected.exit_code == 2 and error["code"] == "WORKFLOW_NOT_BINDABLE"
    assert error["advisory"]["target_files"] == ["existing/proposal.md"]
    ws.require_bindable_anchor(doc, {"status": "draft", "workflow": doc.id}, "existing/proposal.md")
    with pytest.raises(WorkflowNotBindableError):
        ws.require_bindable_anchor(doc, {"status": "draft", "approach": "unassigned"}, "existing/proposal.md")
    write_unit(tmp_path, "existing", "ticket.md", "queued", "approach: unassigned\n")
    assert ws.bind_unit(unit, "custom").binding.workflow == "custom"
    assert ws.resolve_unit(unit, anchor="ticket.md").doc.id == "custom"
    legacy = write_unit(tmp_path, "legacy", "proposal.md", "draft")
    assert ws.bind_unit(legacy).binding.workflow == doc.id

    # A layout override must protect both the inherited and effective anchor names.
    _workflow(tmp_path, "sdd-proposal", "other.md")
    write_config(tmp_path, '[workflow]\ndefault = "another"\n')
    changed = Workspace(tmp_path)
    assert changed.validate_definitions().ok
    for anchor, workflow in (("proposal.md", "another"), ("other.md", "sdd-proposal")):
        target = write_unit(tmp_path, f"moved-{anchor}", anchor, "queued", "approach: unassigned\n")
        before = (target / anchor).read_bytes()
        for selection in (workflow, None):
            with pytest.raises(WorkflowNotBindableError):
                changed.bind_unit(target, selection)
        assert list(target.iterdir()) == [target / anchor]
        assert (target / anchor).read_bytes() == before
    unrelated = write_unit(tmp_path, "unrelated", "ticket.md", "queued", "approach: unassigned\n")
    assert changed.bind_unit(unrelated, "custom").binding.workflow == "custom"


@pytest.mark.parametrize(("override", "anchor"), [(None, "spec.md"), ("other.md", "spec.md"), ("other.md", "other.md")])
def test_binding_exclusions_follow_existing_anchor_aliases(tmp_path: Path, override: str | None, anchor: str) -> None:
    managed = ".devkit/managed/development/workflows/sdd-spec-feature.md"
    (tmp_path / managed).parent.mkdir(parents=True)
    (tmp_path / managed).write_bytes((WORKFLOWS / "sdd-spec-feature.md").read_bytes())
    write_receipt(tmp_path, [{"kind": "workflow", "id": "sdd-spec-feature", "entrypoints": [managed]}])
    if override:
        _workflow(tmp_path, "sdd-spec-feature", override)
    alias = anchor.upper()
    _workflow(tmp_path, "custom", alias)
    write_config(tmp_path, '[workflow]\ndefault = "custom"\n')
    unit = write_unit(tmp_path, "existing", anchor, "active", "approach: adaptive-dev\n")
    original = unit / anchor
    if not (unit / alias).exists():
        # Case-sensitive filesystems allow a distinct anchor with identical bytes.
        separate = write_unit(tmp_path, "separate", anchor, "active", "approach: adaptive-dev\n")
        (separate / alias).write_bytes((separate / anchor).read_bytes())
        assert Workspace(tmp_path).bind_unit(separate, "custom").binding.workflow == "custom"
        (unit / alias).hardlink_to(original)

    before = {path: path.read_bytes() for path in unit.iterdir()}
    for command in (("bind", "--workflow", "custom"), ("envelope", "review", "--anchor", alias)):
        result = run_cli(*command, "-w", str(tmp_path), "--unit", "existing")
        assert result.exit_code == 2 and "(WORKFLOW_NOT_BINDABLE)" in result.stderr, (command, result.output)
        assert {path: path.read_bytes() for path in unit.iterdir()} == before
        assert (unit / alias).samefile(original)


def test_excluded_new_status_refused_before_creating_directory(tmp_path: Path) -> None:
    path = _workflow(tmp_path, "project", "ticket.md")
    path.write_text(path.read_text().replace("stages:", "binding_exclusions: {status: [deferred]}\nstages:"))
    result = run_cli("new", "-w", str(tmp_path), "idea", "--workflow", "project", "--status", "deferred")
    assert result.exit_code == 2 and "(WORKFLOW_NOT_BINDABLE)" in result.stderr
    assert not (tmp_path / ".devkit/transient/work").exists()


@pytest.mark.parametrize("protected", ["ticket.md", "protected.md"])
def test_recheck_anchor_before_using_saved_reference_or_handoff_plan(tmp_path: Path, protected: str) -> None:
    source = _workflow(tmp_path, "source", "ticket.md")
    source.write_text(source.read_text().replace("stages:", "next: [{workflow: target}]\nstages:"))
    target = _workflow(tmp_path, "target", "ticket.md")
    guard = target if protected == "ticket.md" else _workflow(tmp_path, "guard", protected)
    guard.write_text(guard.read_text().replace("stages:", "binding_exclusions: {owner: [external]}\nstages:"))
    unit = write_unit(tmp_path, "existing", "ticket.md", extra="workflow: source\n")
    if protected != "ticket.md":
        (unit / protected).hardlink_to(unit / "ticket.md")
    ws = Workspace(tmp_path)
    ref = ws.resolve_unit(unit, anchor="ticket.md")
    plan = plan_handoff(ws, ref, ws.evaluate_unit(ref), "target")
    write_unit(tmp_path, "existing", "ticket.md", extra="workflow: source\nowner: external\n")
    before = ref.anchor_path.read_bytes()
    with pytest.raises(WorkflowNotBindableError):
        ws.evaluate_unit(ref)
    with pytest.raises(WorkflowNotBindableError):
        record_answer(ws, ref, "feedback:x", "accept", ["note"])
    with pytest.raises(WorkflowNotBindableError):
        apply_handoff(plan)
    assert set(unit.iterdir()) == {ref.anchor_path, unit / protected}
    assert ref.anchor_path.read_bytes() == before


def _guard_spec(root: Path) -> None:
    guard = _workflow(root, "guard", "spec.md")
    guard.write_text(guard.read_text().replace("stages:", "binding_exclusions: {approach: [adaptive-dev]}\nstages:"))


def test_binding_checks_both_ends_of_a_link_between_units(tmp_path: Path) -> None:
    _guard_spec(tmp_path)
    _workflow(tmp_path, "custom", "ticket.md")
    unit = tmp_path / "existing"
    unit.mkdir()
    ticket = unit / "ticket.md"
    other = write_unit(tmp_path, "other", "spec.md", extra="approach: adaptive-dev\n")
    spec = other / "spec.md"
    before = spec.read_bytes()
    ticket.symlink_to(spec)
    result = run_cli("bind", "-w", str(tmp_path), "--unit", "existing", "--workflow", "custom")
    assert result.exit_code == 2 and "(WORKFLOW_NOT_BINDABLE)" in result.stderr
    assert list(unit.iterdir()) == [ticket] and ticket.is_symlink()
    assert list(other.iterdir()) == [spec] and spec.read_bytes() == before

    # The same metadata on an unrelated target is allowed.
    ticket.unlink()
    unrelated = other / "notes.md"
    unrelated.write_bytes(before)
    selected = unit / "spec.md"
    selected.symlink_to(unrelated)
    with pytest.raises(WorkflowNotBindableError):
        Workspace(tmp_path).bind_unit(unit, "guard")
    assert unrelated.read_bytes() == before
    selected.unlink()
    ticket.symlink_to(unrelated)
    assert Workspace(tmp_path).bind_unit(unit, "custom").binding.workflow == "custom"
    assert ticket.is_symlink() and "workflow: custom" in unrelated.read_text()
    assert spec.read_bytes() == before


@pytest.mark.parametrize("via_directory_link", [False, True])
def test_binding_checks_intermediate_anchor_and_its_aliases(tmp_path: Path, via_directory_link: bool) -> None:
    _guard_spec(tmp_path)
    _workflow(tmp_path, "custom", "ticket.md")
    unit = tmp_path / "existing"
    unit.mkdir()
    other = tmp_path / "other"
    other.mkdir()
    shared = write_unit(tmp_path, "shared", "notes.md", "active", "approach: adaptive-dev\n")
    target = shared / "notes.md"
    ticket = unit / "ticket.md"
    spec = other / "spec.md"
    spec.symlink_to("../shared/notes.md")
    if via_directory_link:
        # Traversing bridge/.. reaches other, where the protected name aliases the relay.
        (other / "nested").mkdir()
        (tmp_path / "bridge").symlink_to("other/nested", target_is_directory=True)
        (other / "relay.md").symlink_to("../shared/notes.md")
        ticket.symlink_to("../bridge/../relay.md")
    else:
        ticket.symlink_to("../other/spec.md")
    assert ticket.samefile(spec) and spec.samefile(target)
    before = target.read_bytes()
    entries = set(tmp_path.rglob("*"))
    links = {path: path.readlink() for path in entries if path.is_symlink()}

    result = run_cli("bind", "-w", str(tmp_path), "--unit", "existing", "--workflow", "custom")
    assert result.exit_code == 2 and "(WORKFLOW_NOT_BINDABLE)" in result.stderr
    assert set(tmp_path.rglob("*")) == entries
    assert all(path.readlink() == link for path, link in links.items())
    assert target.read_bytes() == before


@pytest.mark.parametrize("directory", ["existing", "other"])
def test_handoff_rechecks_a_new_link_before_writing_a_decision(tmp_path: Path, directory: str) -> None:
    _guard_spec(tmp_path)
    source = _workflow(tmp_path, "source", "ticket.md")
    source.write_text(source.read_text().replace("stages:", "next: [{workflow: target}]\nstages:"))
    _workflow(tmp_path, "target", "ticket.md")
    unit = write_unit(tmp_path, "existing", "ticket.md", extra="workflow: source\n")
    ws = Workspace(tmp_path)
    ref = ws.resolve_unit(unit)
    evaluation = ws.evaluate_unit(ref)
    plan = plan_handoff(ws, ref, evaluation, "target")
    other = write_unit(tmp_path, directory, "spec.md", extra="approach: adaptive-dev\n")
    spec = other / "spec.md"
    before = spec.read_bytes()
    ref.anchor_path.unlink()
    with pytest.raises(AnchorInvalidError):
        apply_handoff(plan)
    ref.anchor_path.symlink_to(spec)
    with pytest.raises(WorkflowNotBindableError):
        apply_handoff(plan)
    with pytest.raises(WorkflowNotBindableError):
        plan_handoff(ws, ref, evaluation, "target")
    assert set(unit.iterdir()) | set(other.iterdir()) == {ref.anchor_path, spec}
    assert ref.anchor_path.is_symlink() and spec.read_bytes() == before


def test_looping_candidate_is_independent_of_selected_anchor(tmp_path: Path) -> None:
    _guard_spec(tmp_path)
    _workflow(tmp_path, "custom", "ticket.md")
    unit = write_unit(tmp_path, "existing", "ticket.md", extra="approach: adaptive-dev\n")
    loop = unit / "spec.md"
    loop.symlink_to(loop)
    ws = Workspace(tmp_path)
    ref = ws.bind_unit(unit, "custom")
    assert ref.binding.workflow == "custom" and loop.is_symlink()
    ref.anchor_path.unlink()
    ref.anchor_path.symlink_to(loop)
    with pytest.raises(AnchorInvalidError):
        ws.evaluate_unit(ref)
