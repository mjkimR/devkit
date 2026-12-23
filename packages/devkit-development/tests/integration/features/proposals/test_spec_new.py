from __future__ import annotations

import json
from pathlib import Path

import pytest
from click.testing import CliRunner, Result
from devkit_core.core import FrontmatterError
from devkit_core.core.frontmatter import parse
from devkit_dist.cli import cli as devkit_cli
from spec_support.proposals import MONTH, STAMP, TODAY, WORKFLOW, spec_dir, write_workflow
from spec_support.types import Write

from devkit_spec.base.errors import SpecExistsError, SpecSlugError, SpecWorkflowError, SpecWriteError
from devkit_spec.features.proposals import SKELETON_MARKER, CreateProposalUseCase, create_spec


def _spec_new(workspace: Path, *args: str) -> Result:
    return CliRunner().invoke(devkit_cli, ["spec", "new", *args, "-w", str(workspace)])


def _meta(path: Path) -> dict[str, object]:
    data = parse(path.read_text(encoding="utf-8")).data
    assert data is not None
    return data


@pytest.mark.contract(
    "CAP-DLV-spec-bundles#slug-normalization",
    "CAP-DLV-spec-bundles#skeleton-marker",
    "CAP-DLV-spec-bundles#binding",
)
def test_creates_a_bound_bundle(workspace: Path) -> None:
    write_workflow(workspace, "sdd-spec-feature")
    created = create_spec(workspace, "SPEC-Login Flow", title="Login: Flow", day=TODAY)
    target = spec_dir(workspace, "login-flow")
    assert created.to_dict() == {
        "id": "SPEC-login-flow",
        "dir": f"specs/{MONTH}/{STAMP}-login-flow",
        "workflow": "sdd-spec-feature",
        "namespace": None,
        "next_command": f"uv run devkit workflow next --unit specs/{MONTH}/{STAMP}-login-flow",
        "notices": [],
    }
    spec = _meta(target / "spec.md")
    assert spec["id"] == "SPEC-login-flow" and spec["title"] == "Login: Flow" and spec["status"] == "planned"
    assert spec["workflow"] == "sdd-spec-feature" and "workflow_hash" not in spec
    assert "kind" not in spec
    assert _meta(target / "plan.md") == {"id": "PLAN-login-flow", "spec": "SPEC-login-flow"}
    assert _meta(target / "tasks.md") == {
        "id": "TASKS-login-flow",
        "spec": "SPEC-login-flow",
        "plan": "PLAN-login-flow",
    }
    for name in ("spec.md", "plan.md", "tasks.md"):
        lines = (target / name).read_text(encoding="utf-8").split("\n")
        assert lines[lines.index("---", 1) + 1] == SKELETON_MARKER, name
    text = (target / "spec.md").read_text(encoding="utf-8")
    assert "Handed off" not in text and "Carried Proposal Notes" not in text
    assert "### [AC-01] <scenario>" in text
    assert "_Requirements: AC-01_" in (target / "tasks.md").read_text(encoding="utf-8")


@pytest.mark.contract("CAP-DLV-spec-bundles#bugfix-bundles-start-with-spec-md-only")
def test_a_bugfix_spec_starts_with_spec_md_and_no_kind_field(workspace: Path) -> None:
    write_workflow(workspace, "sdd-spec-bugfix")
    created = create_spec(workspace, "crash", workflow="sdd-spec-bugfix", day=TODAY)
    target = spec_dir(workspace, "crash")
    spec = _meta(target / "spec.md")
    assert created.workflow == "sdd-spec-bugfix" and "kind" not in spec and spec["workflow"] == "sdd-spec-bugfix"
    # The sdd-spec-bugfix workflow writes plan.md and tasks.md in its plan-tasks stage.
    assert sorted(path.name for path in target.iterdir()) == ["spec.md"]


@pytest.mark.parametrize("definition", [None, WORKFLOW.format(id="sdd-spec-bugfix").replace("schema_version: 1", "")])
@pytest.mark.contract("CAP-DLV-spec-bundles#binding", "CAP-DLV-spec-bundles#validate-before-writing")
def test_an_unbindable_workflow_writes_nothing(workspace: Path, definition: str | None) -> None:
    if definition is not None:
        write_workflow(workspace, "sdd-spec-bugfix", definition)
    with pytest.raises(SpecWorkflowError) as raised:
        create_spec(workspace, "crash", workflow="sdd-spec-bugfix", day=TODAY)
    assert raised.value.code == "SPEC_WORKFLOW_INVALID"
    assert not (workspace / "specs").exists()


def test_a_workflow_path_outside_the_discovered_definitions_is_refused(workspace: Path, write: Write) -> None:
    write_workflow(workspace, "sdd-session-feature")
    write("elsewhere/sdd-session-feature.md", WORKFLOW.format(id="sdd-session-feature"))
    with pytest.raises(SpecWorkflowError) as raised:
        create_spec(workspace, "moved", workflow="elsewhere/sdd-session-feature.md", day=TODAY)
    assert raised.value.code == "SPEC_WORKFLOW_INVALID"
    assert any("WORKFLOW_NOT_BINDABLE" in detail for detail in raised.value.details)
    assert not (workspace / "specs").exists()
    # The discovered definition named by its path binds its id.
    created = create_spec(workspace, "kept", workflow=".devkit/workflows/sdd-session-feature.md", day=TODAY)
    assert created.workflow == "sdd-session-feature"


def test_without_the_default_workflow_the_spec_stays_unbound(workspace: Path) -> None:
    created = create_spec(workspace, "loose", day=TODAY)
    assert created.workflow is None and created.next_command is None
    assert [notice.code for notice in created.notices] == ["SPEC_UNBOUND"]
    assert "workflow" not in _meta(spec_dir(workspace, "loose") / "spec.md")


@pytest.mark.parametrize(
    ("error", "raised_type"), [(FrontmatterError("bad"), FrontmatterError), (RuntimeError("bug"), SpecWriteError)]
)
@pytest.mark.contract("CAP-DLV-spec-bundles#roll-back-on-failure")
def test_any_failure_while_writing_is_rolled_back(
    workspace: Path, monkeypatch: pytest.MonkeyPatch, error: Exception, raised_type: type[Exception]
) -> None:
    write_workflow(workspace, "sdd-spec-feature")

    def write_binding(*_: object) -> None:
        raise error

    monkeypatch.setattr("devkit_spec.features.proposals.usecases.specs.write_binding", write_binding)
    with pytest.raises(raised_type) as raised:
        create_spec(workspace, "broken", day=TODAY)
    assert not (workspace / "specs").exists()
    if isinstance(raised.value, SpecWriteError):
        assert raised.value.message == "creating SPEC-broken failed; the files it wrote were removed"


@pytest.mark.contract("CAP-DLV-spec-bundles#roll-back-on-failure")
def test_an_interrupted_write_is_rolled_back_and_can_be_rerun(workspace: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    write_workflow(workspace, "sdd-spec-feature")
    write_text = Path.write_text
    interrupt = KeyboardInterrupt()

    def interrupted(path: Path, data: str, encoding: str | None = None) -> int:
        if path.name != "plan.md":
            return write_text(path, data, encoding=encoding)
        write_text(path, data[: len(data) // 2], encoding=encoding)
        raise interrupt

    with monkeypatch.context() as patch:
        patch.setattr(Path, "write_text", interrupted)
        with pytest.raises(KeyboardInterrupt) as raised:
            create_spec(workspace, "stopped", day=TODAY)
    assert raised.value is interrupt
    assert not (workspace / "specs").exists()

    create_spec(workspace, "stopped", day=TODAY)
    assert sorted(path.name for path in spec_dir(workspace, "stopped").iterdir()) == ["plan.md", "spec.md", "tasks.md"]


@pytest.mark.contract("CAP-DLV-spec-bundles#roll-back-on-failure")
def test_an_interrupt_right_after_the_directory_leaves_nothing(
    workspace: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    write_workflow(workspace, "sdd-spec-feature")
    mkdir = Path.mkdir

    def interrupted(path: Path, mode: int = 0o777, parents: bool = False, exist_ok: bool = False) -> None:
        mkdir(path, mode, parents, exist_ok)
        if path == spec_dir(workspace, "stopped"):
            raise KeyboardInterrupt

    with monkeypatch.context() as patch:
        patch.setattr(Path, "mkdir", interrupted)
        with pytest.raises(KeyboardInterrupt):
            create_spec(workspace, "stopped", day=TODAY)
    assert not (workspace / "specs").exists()
    create_spec(workspace, "stopped", day=TODAY)


@pytest.mark.parametrize("error", [FrontmatterError("bad"), RuntimeError("bug")])
@pytest.mark.contract("CAP-DLV-spec-bundles#roll-back-on-failure")
def test_an_incomplete_roll_back_says_so(workspace: Path, monkeypatch: pytest.MonkeyPatch, error: Exception) -> None:
    write_workflow(workspace, "sdd-spec-feature")

    def write_binding(*_: object) -> None:
        raise error

    def rmtree(path: object, *_: object, **__: object) -> None:
        raise OSError("simulated failure")

    monkeypatch.setattr("devkit_spec.features.proposals.usecases.specs.write_binding", write_binding)
    monkeypatch.setattr("devkit_spec.features.proposals.usecases.specs.shutil.rmtree", rmtree)
    with pytest.raises(SpecWriteError) as raised:
        create_spec(workspace, "broken", day=TODAY)
    assert "roll-back was incomplete" in raised.value.message and "were removed" not in raised.value.message
    assert any("could not be removed: simulated failure" in detail for detail in raised.value.details)
    assert (workspace / "specs").is_dir(), "what the roll-back could not remove is left in place"


@pytest.mark.contract("CAP-DLV-spec-bundles#one-slug-one-unit", "CAP-DLV-spec-bundles#slug-normalization")
def test_refuses_a_taken_slug(workspace: Path, write: Write) -> None:
    write("specs/2026-09/20260901-old/spec.md", "---\nid: SPEC-old\nstatus: completed\n---\n")
    with pytest.raises(SpecExistsError) as raised:
        create_spec(workspace, "old", day=TODAY)
    assert raised.value.target_files == ("specs/2026-09/20260901-old/spec.md",)
    CreateProposalUseCase().execute(workspace, "idea")
    with pytest.raises(SpecExistsError):
        create_spec(workspace, "idea", day=TODAY)
    write(f"specs/{MONTH}/{STAMP}-dir/notes.md", "x\n")
    with pytest.raises(SpecExistsError):
        create_spec(workspace, "dir", day=TODAY)
    with pytest.raises(SpecSlugError):
        create_spec(workspace, "!!", day=TODAY)
    assert not spec_dir(workspace, "old").exists() and not spec_dir(workspace, "idea").exists()


@pytest.mark.contract("CAP-DLV-spec-bundles#one-slug-one-unit")
def test_cli(workspace: Path) -> None:
    write_workflow(workspace, "sdd-spec-feature")
    result = _spec_new(workspace, "demo", "--date", "2026-09-02")
    assert result.exit_code == 0, result.output
    assert result.stdout.splitlines() == [
        "[SPEC: SPEC-demo path=specs/2026-09/20260902-demo workflow=sdd-spec-feature]",
        "[NEXT_CMD: uv run devkit workflow next --unit specs/2026-09/20260902-demo]",
    ]
    assert _meta(workspace / "specs/2026-09/20260902-demo/spec.md")["created"].isoformat() == "2026-09-02"  # type: ignore[union-attr]
    result = CliRunner().invoke(
        devkit_cli,
        ["workflow", "next", "--unit", "specs/2026-09/20260902-demo", "-w", str(workspace), "--format", "json"],
    )
    assert result.exit_code == 0, result.output
    assert json.loads(result.stdout)["stage"]["id"] == "specify"
    result = _spec_new(workspace, "demo", "--date", "2026-09-02", "--format", "json")
    assert result.exit_code == 2 and json.loads(result.stdout)["error"]["code"] == "SPEC_EXISTS"
    result = _spec_new(workspace, "other", "--workflow", "missing")
    assert result.exit_code == 2 and "(SPEC_WORKFLOW_INVALID)" in result.stderr


@pytest.mark.contract("CAP-HARN-agent-guidance#living-spec-and-scope")
def test_a_feature_spec_lives_under_its_month_and_dated_slug(workspace: Path) -> None:
    # Unbound, so the layout is the command's own, not one the test workflow declares.
    result = _spec_new(workspace, "Layout Check", "--date", "2026-03-07")
    assert result.exit_code == 0, result.output
    assert "path=specs/2026-03/20260307-layout-check" in result.stdout
    target = workspace / "specs/2026-03/20260307-layout-check"
    assert (target / "spec.md").is_file()
    assert [p.relative_to(workspace).as_posix() for p in (workspace / "specs").rglob("*") if p.is_dir()] == [
        "specs/2026-03",
        "specs/2026-03/20260307-layout-check",
    ]
