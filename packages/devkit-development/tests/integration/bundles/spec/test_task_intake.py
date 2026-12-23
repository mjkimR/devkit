"""Exercise the examples and routing contracts shipped to an SDD Host."""

from __future__ import annotations

import json
import re
import shutil
from pathlib import Path

import pytest
from click.testing import CliRunner
from devkit_dist.cli import cli
from distsupport.guidance import assert_rule
from spec_support.bundle_text import raw

ENTRY = ".agents/skills/spec/SKILL.md"


def test_projected_intake_and_session_resume(synced_template: Path) -> None:
    root = (synced_template / "AGENTS.md").read_text()
    pointer = raw("guidance/development-pointer.md").strip()
    assert root.count(pointer) == 1
    assert_rule(pointer, "new task", "`uv run devkit config task-approach`", "explicit", "`/spec`", "`/adaptive-dev`")
    assert_rule(pointer, "verify original evidence on resume", "get-context development")
    assert_rule(raw("context/sdd.md"), "adaptive-dev guidance", "independent project", "no implicit Unit")
    skill = (synced_template / ENTRY).read_text()
    # The resolver returns the project default, so a new request reads no `config show` first.
    assert "config show" not in pointer
    assert "config show" not in skill
    constitution = raw("context/sdd.md")
    assert_rule(constitution, "before intake", "new request once", "config task-approach", "either default")
    assert_rule(constitution, "ordinary new work inherits", "configuration.development.approach", "default `sdd`")
    assert_rule(constitution, "without starting a task", "uv run devkit config show")
    assert constitution.count("config show") == 1
    assert_rule(skill, "reuse the existing routing result")
    assert (
        skill.index("config task-approach") < skill.index("Playbook discovery at intake") < skill.index("2. Classify")
    )
    assert skill.count("devkit playbook search") == 1
    assert_rule(skill, "explicit new selector", "automatic routing", "supply no selector")
    assert_rule(skill, "ordinary intake", "omit `entry`", "first returned", "record-free session")
    assert_rule(skill, "selector targets live work", "stop", "legacy-record", "legacy-confirmed")
    assert_rule(skill, "resume the verified stage", "without repeating intake or classification")
    assert_rule(skill, "devkit status --bundles", "devkit-development", "devkit sync --check", "authorized repair")
    assert_rule(raw("skills/spec-next/SKILL.md"), "orientation selects no approach", "verify the continuation")


@pytest.mark.parametrize("default", [None, "sdd", "adaptive-dev"])
def test_installed_task_examples_survive_a_session_without_files(
    synced_template: Path, workspace: Path, default: str | None
) -> None:
    entry, resume = re.findall(r"```json\n(.*?)\n```", (synced_template / ENTRY).read_text(), re.S)
    config = workspace / ".devkit/config.toml"
    if default:
        config.write_text(f'[development]\napproach = "{default}"\n')
    before = {p: p.read_bytes() for p in workspace.rglob("*") if p.is_file()}

    def resolve(request: str) -> dict[str, str]:
        result = CliRunner().invoke(cli, ["config", "task-approach", "-w", str(workspace)], input=request)
        assert result.exit_code == 0, result.output
        data = json.loads(result.output)
        assert data["project"]["approach"] == (default or "sdd")
        return data["task"]

    adaptive = resolve('{"mode":"new","task_id":"probe","entry":"/adaptive-dev"}')
    assert adaptive == {"task_id": "probe", "approach": "adaptive-dev", "origin": "/adaptive-dev"}
    selected = resolve(entry)
    assert selected == {"task_id": "api7", "approach": "sdd", "origin": "/spec"}
    assert resolve('{"mode":"new","task_id":"concurrent"}')["approach"] == (default or "sdd")
    assert resolve(resume) == selected
    assert resolve('{"mode":"new","task_id":"next"}')["approach"] == (default or "sdd")
    assert {p: p.read_bytes() for p in workspace.rglob("*") if p.is_file()} == before

    default = "sdd" if default == "adaptive-dev" else "adaptive-dev"
    config.write_text(f'[development]\napproach = "{default}"\n')
    assert resolve(resume) == selected
    continuation = {"mode": "continue", "task_id": "probe", "state": "active", "evidence": [adaptive]}
    assert resolve(json.dumps(continuation)) == adaptive
    assert resolve('{"mode":"new","task_id":"after"}')["approach"] == default


def test_invoking_host_detects_missing_skill_before_intake(synced_template: Path, tmp_path: Path) -> None:
    def omit_entry(folder: str, names: list[str]) -> set[str]:
        return {"SKILL.md"} if Path(folder) == (synced_template / ENTRY).parent else set()

    project = shutil.copytree(synced_template, tmp_path / "repo", ignore=omit_entry)
    pointer = (project / "AGENTS.md").read_text()
    assert_rule(pointer, "`/spec`", "get-context development", "stop", "prerequisites", "missing")
    assert_rule(raw("AGENTS.md"), "devkit-development", "bundle selection", "sync")
    check = CliRunner().invoke(cli, ["sync", "--check", "-w", str(project)])
    assert check.exit_code == 1, check.stdout + check.stderr
    assert ENTRY in check.stdout + check.stderr
    assert not (project / ENTRY).exists()
    assert not (project / "specs").exists()


def test_task_evidence_reaches_guards_workers_and_fresh_handoff(synced_template: Path) -> None:
    constitution = raw("context/sdd.md")
    assert_rule(
        constitution, "dispatch", "workflow writes", "Git actions", "final checks", "spec policy --task-context"
    )
    assert_rule(constitution, "either default", "spec new", "padr", "accept", "accept-plan", "handoff")
    assert_rule(constitution, "retire the reference", "task completion")
    assert_rule(raw("skills/spec-delegate/references/payload.md"), "task_context", "all attributable evidence")
    for role in ("planning-worker", "development-worker", "git-operator"):
        projection = (synced_template / f".claude/agents/{role}.md").read_text()
        assert_rule(projection, "task_context", "spec policy --task-context", "missing", "non-SDD")
    assert_rule(raw("skills/spec-orchestrate/references/git-operator-dispatch.md"), "task_context", "per job")
    assert_rule(raw("skills/spec-review-proposal/SKILL.md"), "after these checks", "recover", "--task-context", "stop")


def test_deferral_and_adoption_preserve_the_delivery_boundary() -> None:
    entry = raw("skills/spec/SKILL.md")
    assert entry.index("references/backlog.md") < entry.index("config task-approach")
    assert_rule(entry, "SDD pickup", "proposals-catalog.md#sdd-adoption", "in place of")
    backlog = raw("skills/spec/references/backlog.md")
    assert_rule(backlog, "shared-backlog", "lookup or deferral", "stop before delivery intake", "explicit decision")
    assert_rule(backlog, "published unclaimed request", "New request once", "retries", "original task")
    assert_rule(backlog, "request and rationale", "status: queued", "approach: unassigned", "until pickup")
    assert_rule(backlog, "published source", "unclaimed", "conflicting branch", "shared publication")
    adoption = raw("skills/spec/references/proposals-catalog.md")
    assert_rule(adoption, "matching SDD continuation", "sdd-proposal")
    assert_rule(
        adoption,
        "isolated candidate",
        "devkit spec proposal new --help",
        "--from-queue",
        "stop before editing",
        "devkit spec proposal new <slug>",
        "--task-kind feature",
        "--task-context JSON",
        "preserve the source",
        "never fall back",
    )
    assert_rule(adoption, "same ID", "supporting files", "materials/pickup.yaml", "published source")
    assert_rule(adoption, "publish", "before planning", "original proposal ID", "source revision", "task identity")
    assert_rule(raw("skills/spec/references/completion.md"), "explicitly deferred", "queue a neutral request")


def test_retirement_example_carries_the_same_rejection_evidence() -> None:
    retirement = raw("skills/spec/references/feedback-retirement.md")
    assert_rule(retirement, "decision commit", "preserve trailers through squash")
    assert_rule(retirement, "reject", "delete", "session", "decompose", "supersede", "abandon")
    assert_rule(retirement, "overlapping feedback", "branch status", "reopened item requires a move")
    declaration = "reject PROP-api7 FB-example=resolved"
    assert f"git -c devkit.retirement='{declaration}' commit" in retirement
    assert f"--trailer 'Devkit-Retirement: {declaration}'" in retirement
