"""The delivery workflows and role contracts the ``development`` bundle ships, as ``devkit workflow`` sees them after sync."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest
import yaml
from devkit_agt.features.workflow import RoleContract, discover_roles
from devkit_dist.features.project.repositories.receipt import load_receipt
from distsupport.guidance import assert_rule
from spec_support.bundle_text import BUNDLE, flat, raw

WORKFLOWS = (
    "sdd-session-feature",
    "sdd-session-bugfix",
    "sdd-spec-feature",
    "sdd-spec-bugfix",
    "sdd-proposal",
)
GATES = {"plan-accept", "dev-integration", False}
ROLES = ("triage", "decomposer")
# Spec role files and the `essential` bundle's generic subagent that carries each.
ROLE_FILES = {"challenger": "reviewer", "reconcile-reviewer": "reviewer", "code-reviewer": "reviewer", "scout": "scout"}
AGENT_FILES = (".claude/agents/{role}.md", ".codex/agents/{role}.toml", ".agents/agents/{role}.md")


def _devkit(*args: str) -> subprocess.CompletedProcess[str]:
    env = {key: value for key, value in os.environ.items() if not key.startswith("DEVKIT_")}
    return subprocess.run(
        [sys.executable, "-m", "devkit_dist", *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=env,
        check=False,
    )


@pytest.mark.contract(
    "CAP-DLV-delivery-workflows#one-definition-per-classification",
    "CAP-DLV-delivery-workflows#shared-stages-are-identical",
)
def test_the_workflows_validate_with_roles_checked_and_shared_stages_equal(synced_template: Path) -> None:
    result = _devkit("workflow", "validate", "-w", str(synced_template), "--format", "json")
    assert result.returncode == 0, result.stdout + result.stderr
    report = json.loads(result.stdout)
    assert report["ok"] and report["roles_checked"], report
    assert not report["errors"] and not report["notices"], report
    assert sorted(item["id"] for item in report["definitions"]) == sorted(WORKFLOWS)
    assert "SHARED_STAGE_MISMATCH" not in result.stdout and "WORKFLOW_ROLES_UNCHECKED" not in result.stdout


def test_every_role_is_projected_for_every_agent(synced_template: Path) -> None:
    for role in ROLES:
        assert (synced_template / f".devkit/managed/development/subagents/{role}.md").is_file()
        for pattern in AGENT_FILES:
            assert (synced_template / pattern.format(role=role)).is_file(), pattern.format(role=role)
    for role, generic in ROLE_FILES.items():
        assert (synced_template / f".devkit/managed/development/roles/{role}.md").is_file()
        assert (synced_template / f".devkit/managed/essential/subagents/{generic}.md").is_file()
        for pattern in AGENT_FILES:
            assert (synced_template / pattern.format(role=generic)).is_file(), pattern.format(role=generic)
            if role != generic:
                assert not (synced_template / pattern.format(role=role)).exists(), pattern.format(role=role)


@pytest.mark.contract("CAP-DLV-delivery-roles#spawn-by-role-file")
def test_stage_roles_resolve_to_spec_role_files_on_their_generic_subagent(synced_template: Path) -> None:
    vocabulary = discover_roles(synced_template, ".devkit/roles", load_receipt(synced_template))
    assert vocabulary is not None and vocabulary.problems == ()
    for role, generic in ROLE_FILES.items():
        assert vocabulary.roles[role] == RoleContract(f".devkit/managed/development/roles/{role}.md", generic)
    assert vocabulary.roles["reviewer"] == RoleContract(".devkit/managed/essential/subagents/reviewer.md")
    assert vocabulary.roles["triage"] == RoleContract(".devkit/managed/development/subagents/triage.md")


@pytest.mark.parametrize("worker", ["development-worker", "planning-worker"])
def test_a_worker_is_projected_with_its_host_execution_contract(synced_template: Path, worker: str) -> None:
    source = synced_template / f".devkit/managed/development/subagents/{worker}.md"
    assert source.is_file()
    assert (synced_template / f".claude/agents/{worker}.md").is_file()
    assert (synced_template / f".agents/agents/{worker}.md").is_file()
    projection = tomllib.loads((synced_template / f".codex/agents/{worker}.toml").read_text(encoding="utf-8"))
    assert set(projection) == {"name", "description", "sandbox_mode", "developer_instructions"}
    assert projection["name"] == worker
    assert projection["sandbox_mode"] == "workspace-write"
    prompt = projection["developer_instructions"]
    body = source.read_text(encoding="utf-8").split("---\n", 2)[2].lstrip("\n")
    assert prompt.endswith(body.rstrip("\n") + "\n")
    prose = flat(prompt)
    assert "Host projection: emulated." in prose
    assert "The host does not enforce the contract's boundaries itself" in prose
    assert "## Procedure" in prose
    assert_rule(prompt, "Codex", "`workspace-write`", "confines no path")


def test_no_skill_is_projected_for_a_procedure_only_a_role_runs(synced_template: Path) -> None:
    for skill in ("spec-scout", "spec-challenge"):
        assert not (synced_template / f".claude/skills/{skill}").exists(), skill
        assert not (synced_template / f".agents/skills/{skill}").exists(), skill
    assert (synced_template / ".claude/agents/scout.md").read_text(encoding="utf-8").count("\n## Procedure\n") == 1


@pytest.mark.parametrize("workflow", WORKFLOWS)
def test_show_renders_each_workflow(synced_template: Path, workflow: str) -> None:
    result = _devkit("workflow", "show", workflow, "-w", str(synced_template))
    assert result.returncode == 0, result.stdout + result.stderr
    assert result.stdout.startswith(f"[WORKFLOW: {workflow} ")


@pytest.mark.parametrize("workflow", WORKFLOWS)
@pytest.mark.contract("CAP-DLV-delivery-workflows#definitions-are-authoritative")
def test_show_reports_stage_order_checks_gates_and_returns_from_the_definition(
    synced_template: Path, workflow: str
) -> None:
    result = _devkit("workflow", "show", workflow, "-w", str(synced_template), "--format", "json")
    assert result.returncode == 0, result.stdout + result.stderr
    shown = json.loads(result.stdout)
    data = _definition(workflow)
    stages = data["stages"]
    assert isinstance(stages, list)
    assert [stage["id"] for stage in shown["stages"]] == [stage["id"] for stage in stages]
    for got, want in zip(shown["stages"], stages, strict=True):
        assert (got["entry"], got["exit"], got["returns"]) == (want["entry"], want["exit"], want["returns"]), want["id"]
        assert got["human_gate"] == (want["human_gate"] or None), want["id"]
    declared = data.get("checks") or []
    assert isinstance(declared, list)
    assert [(c["name"], c["class"]) for c in shown["checks"]] == [(c["name"], c["class"]) for c in declared]
    assert shown["gates"] == (data.get("gates") or {})


@pytest.mark.parametrize("workflow", ["sdd-spec-feature", "sdd-spec-bugfix"])
@pytest.mark.contract("CAP-DLV-delivery-workflows#explicit-task-authorization")
def test_a_spec_unit_passes_intent_without_a_gate(synced_template: Path, tmp_path: Path, workflow: str) -> None:
    synced = tmp_path / "synced"
    shutil.copytree(synced_template, synced)
    slug = workflow.removeprefix("sdd-spec-")
    created = _devkit("workflow", "new", slug, "--workflow", workflow, "--date", "2026-01-15", "-w", str(synced))
    assert created.returncode == 0, created.stderr
    unit = synced / f"specs/2026-01/20260115-{slug}"
    assert (unit / "spec.md").is_file(), created.stdout
    assert f"workflow: {workflow}" in (unit / "spec.md").read_text(encoding="utf-8")

    step = _devkit("workflow", "next", "--unit", str(unit), "-w", str(synced))
    assert step.returncode == 0, step.stderr
    assert "[DONE: intent" in step.stdout
    assert "gate:plan-intent" not in step.stdout


def test_a_proposal_unit_is_a_proposal_bundle(synced_template: Path, tmp_path: Path) -> None:
    synced = tmp_path / "synced"
    shutil.copytree(synced_template, synced)
    created = _devkit("workflow", "new", "idea", "--workflow", "sdd-proposal", "-w", str(synced))
    assert created.returncode == 0, created.stderr
    unit = synced / "docs/work/proposals/PROP-idea"
    assert (unit / "proposal.md").is_file(), created.stdout

    step = _devkit("workflow", "next", "--unit", str(unit), "-w", str(synced))
    assert step.returncode == 0, step.stderr
    assert "[DONE: intent-proposal" in step.stdout
    assert "gate:plan-intent" not in step.stdout


def _definition(workflow: str) -> dict[str, object]:
    return yaml.safe_load(raw(f"workflows/{workflow}.md").split("---\n", 2)[1])


@pytest.mark.parametrize("workflow", WORKFLOWS)
@pytest.mark.contract("CAP-DLV-delivery-workflows#decision-boundaries-and-authority")
def test_the_gates_fix_their_policies_and_integration_is_answered_by_given(workflow: str) -> None:
    data = _definition(workflow)
    gates = {stage.get("human_gate") for stage in data["stages"]}  # type: ignore[union-attr]
    expected: dict[str, dict[str, object]] = {}
    for gate in ("plan-accept",):  # policy delegation preserves the gate and its checks
        if gate in gates:
            expected[gate] = {"policies": ["ask", "auto"]}
    if "dev-integration" in gates:  # ask or auto; off would skip integration
        expected["dev-integration"] = {"answer": "given", "policies": ["ask", "auto"]}
    assert data.get("gates") == expected


@pytest.mark.parametrize("workflow", WORKFLOWS)
@pytest.mark.contract(
    "CAP-DLV-delivery-workflows#gates-are-named-activity-decision",
    "CAP-DLV-delivery-workflows#no-development-direction-gate",
)
def test_only_the_three_named_gates_are_used_and_development_has_no_direction_gate(workflow: str) -> None:
    stages = _definition(workflow)["stages"]
    assert {stage.get("human_gate") for stage in stages} <= GATES  # type: ignore[union-attr]
    assert "direction" not in {stage["id"] for stage in stages}  # type: ignore[union-attr]
    names = [token for stage in stages for token in str(stage["name"]).split()]  # type: ignore[union-attr]
    assert not any(token in names for token in ("G1", "G2", "G3", "E"))
    for stage in stages:  # type: ignore[union-attr]
        assert all(ret["to"] != "direction" for ret in stage.get("returns", [])), stage["id"]


@pytest.mark.parametrize("workflow", ["sdd-session-feature", "sdd-session-bugfix"])
@pytest.mark.contract("CAP-DLV-delivery-workflows#a-session-has-no-unit-and-no-artifacts")
def test_a_session_requires_no_unit_envelope_spec_or_reconcile_artifact(workflow: str) -> None:
    data = _definition(workflow)
    assert "layout" not in data
    for stage in data["stages"]:  # type: ignore[union-attr]
        checks = [*stage["entry"], *stage["exit"]]
        words = ("envelope", "spec.md", "reconcile", "anchor", "tasks")
        assert not any(word in check for check in checks for word in words), stage
        assert not any("envelopes/" in str(item) or "reconcile" in str(item) for item in stage["artifacts"]), stage


@pytest.mark.contract("CAP-DLV-delivery-workflows#one-definition-per-classification")
def test_no_bundle_file_names_the_removed_overall_refactor_kind() -> None:
    removed = re.compile(r"overall[-\s]+refactor", re.IGNORECASE)
    for path in sorted(BUNDLE.rglob("*")):
        if path.is_file() and "__pycache__" not in path.parts:
            document = path.read_bytes().decode("utf-8", errors="replace")
            assert not removed.search(document), path.relative_to(BUNDLE)


def test_no_bundle_file_names_the_retired_host_less_actors_or_mode() -> None:
    retired = re.compile(
        r"local-orchestrated|local orchestration|cloud-pr|cloud agent|cloud run|runner notes|hub invocation"
        r"|work plan item|autohub|local and cloud",
        re.IGNORECASE,
    )
    for path in sorted(BUNDLE.rglob("*")):
        if path.is_file() and "__pycache__" not in path.parts:
            document = path.read_bytes().decode("utf-8", errors="replace")
            assert not retired.search(document), path.relative_to(BUNDLE)


def test_the_executor_declares_the_runner_checks_and_no_runner_owns_a_gate() -> None:
    feature = raw("workflows/sdd-spec-feature.md")
    assert "## Runner notes" not in feature
    assert_rule(
        feature,
        "**`dev-integration` is per integration unit**",
        "the executor declares",
        "`lint-ci-clean`",
        "`merged`",
        "`--given`",
        "integration procedure",
        "`class: runner` check is declared, never evaluated",
    )
    assert flat(feature).count("never evaluated") == 1
    assert "binds the gate to the PR ready state" not in flat(feature)
    assert "runner evidence" not in flat(feature)
    assert_rule(
        feature,
        "feedback breakpoint",
        "adds no stage, check or approval file",
        "living spec reflection",
        "before `dev-integration`",
    )
    assert "owns wait and resume" not in flat(feature)


@pytest.mark.contract("CAP-DLV-delivery-workflows#bugfix-evidence-order")
def test_the_session_bugfix_reproduces_before_it_fixes() -> None:
    order = [stage["id"] for stage in _definition("sdd-session-bugfix")["stages"]]  # type: ignore[union-attr]
    assert order.index("reproduce-session") < order.index("execute-verify")
    feature = [stage["id"] for stage in _definition("sdd-session-feature")["stages"]]  # type: ignore[union-attr]
    assert [stage for stage in order if stage != "reproduce-session"] == feature


def test_plan_accept_is_asked_only_for_a_proposal_in_review() -> None:
    stage = next(s for s in _definition("sdd-proposal")["stages"] if s["id"] == "direction-handoff")  # type: ignore[union-attr]
    assert stage["human_gate"] == "plan-accept"
    assert stage["exit"] == ["frontmatter(proposal.md status reviewing|accepted)"]


@pytest.mark.parametrize("workflow", ["sdd-spec-feature", "sdd-spec-bugfix"])
@pytest.mark.contract("CAP-DLV-delivery-workflows#living-spec-before-dev-integration")
def test_the_living_spec_stage_requires_the_reconcile_check(workflow: str) -> None:
    stage = next(s for s in _definition(workflow)["stages"] if s["id"] == "living-spec-draft")  # type: ignore[union-attr]
    assert stage["exit"] == [
        "frontmatter(reconcile.md status resolved)",
        "envelope-completed(reconcile-check)",
        "anchor-status-completed",
    ]


@pytest.mark.parametrize("case", ["missing", "failed", "zero", "requested-only", "off"])
def test_proposal_sweep_controls_plan_accept(synced_template: Path, tmp_path: Path, case: str) -> None:
    root = tmp_path / "project"
    shutil.copytree(synced_template, root)
    unit = "docs/work/proposals/PROP-sweep"

    def run(*args: str) -> subprocess.CompletedProcess[str]:
        result = _devkit(*args, "-w", str(root))
        assert result.returncode == 0, result.stdout + result.stderr
        return result

    run("workflow", "new", "sweep", "--workflow", "sdd-proposal")
    anchor = root / unit / "proposal.md"
    anchor.write_text(re.sub(r"(?m)^status:.*$", "status: reviewing", anchor.read_text(), count=1))
    if case in {"off", "requested-only"}:
        config = root / ".devkit/config.toml"
        extra = (
            '\n[workflow.stages]\ncollect-feedback = "off"\n'
            if case == "off"
            else '\n[tool.spec.feedback]\ncapture = "requested-only"\n'
        )
        with config.open("a") as stream:
            stream.write(extra)
    if case in {"failed", "zero", "requested-only"}:
        check = {
            "failed": "FAIL uncovered context",
            "zero": "PASS recorded=0 duplicates=0",
            "requested-only": "PASS skipped=capture.requested-only",
        }[case]
        run(
            "workflow",
            "envelope",
            "new",
            "--unit",
            unit,
            "--kind",
            "feedback",
            "--stage",
            "collect-feedback",
            "--summary",
            "Sweep coverage",
            "--check",
            f"swept={check}",
        )
    report = json.loads(run("workflow", "next", "--unit", unit, "--format", "json").stdout)
    assert report["stage"]["id"] == ("collect-feedback" if case in {"missing", "failed"} else "direction-handoff")
    assert any(request["id"] == "gate:plan-accept" for request in report["requests"]) == (
        case in {"zero", "requested-only", "off"}
    )
    assert (root / unit / "envelopes/feedback-01.yaml").exists() == (case in {"failed", "zero", "requested-only"})


@pytest.mark.contract("CAP-DLV-proposal-planning#rejection-discards-the-planning-branch")
def test_a_rejection_records_a_decision_sentence_never_a_quote() -> None:
    """SPEC-rejection-reason-rewritten AC-01, AC-02: the rejection path follows the records rule."""
    workflow = raw("workflows/sdd-proposal.md")
    rejection = raw("skills/spec/references/proposal-rejection.md")
    assert_rule(
        rejection,
        "rejection discards the planning branch",
        "decision and its reason",
        "decision sentence",
        "never as a conversation quote",
    )
    assert "unrewritten" not in workflow and "unrewritten" not in rejection
    playbook = raw("playbooks/feedback-hygiene/SKILL.md")
    assert_rule(
        playbook,
        "`spec_proposal_rejected_pending`",
        "rejection adr",
        "stating the decision and reason",
        "never as a quote",
    )
    assert "quoting the reason" not in playbook


@pytest.mark.contract("CAP-DLV-proposal-planning#rejection-discards-the-planning-branch")
def test_a_rejection_discards_the_planning_branch_and_never_writes_the_status() -> None:
    """SPEC-unmerged-proposal-rejection AC-03, AC-07: one base commit, then the unmerged discard."""
    workflow = raw("workflows/sdd-proposal.md")
    rejection = raw("skills/spec/references/proposal-rejection.md")
    assert_rule(
        rejection,
        "rejection discards the planning branch",
        "never merge a rejected proposal's `plan-<slug>`",
        "never write `status: rejected` on the base",
        "one backlog commit on the base",
        "`devkit worktree finish plan-<slug> --discard`",
        "`origin/plan-<slug>`",
        "write no base commit",
    )
    assert_rule(
        rejection,
        "a `rejected` proposal on the base is legacy",
        "`spec_proposal_rejected_pending`",
        "reverting what the merged planning branch changed outside the proposal directory",
    )
    gate_rules = workflow.split("## Gate rules", 1)[1].split("\n## ", 1)[0]
    assert_rule(
        gate_rules,
        "rejection discards the planning branch",
        "when rejecting a proposal or removing a legacy `rejected` one",
        "`references/proposal-rejection.md`",
    )
    for text in (workflow, rejection):
        assert "Rejection changes the status only" not in text and "status only |" not in text
    assert_rule(workflow, "`rejected`", "legacy, never written", "`references/proposal-rejection.md`")
    playbook = raw("playbooks/feedback-hygiene/SKILL.md")
    assert_rule(
        playbook, "`spec_proposal_rejected_pending`", "legacy or mistakenly merged", "revert what the merged planning"
    )
    records = raw("skills/spec/references/worker-records.md")
    assert_rule(records, "return to backlog for decomposition", "`choice: null`", "a rejection closes none")
    assert "When a rejection or return to Backlog ends the Planning" not in records
    retirement = raw("skills/spec/references/feedback-retirement.md")
    assert_rule(retirement, "for a rejection", "`git show <ref>:<path>`", "the branch copy wins", "rejection commit")
    template = raw("templates/proposal.md")
    assert "# draft | reviewing | accepted\n" in template and "later hygiene pass" not in template
    assert_rule(template, "on rejection", "status: rejected is never written on the base", "--discard")


@pytest.mark.parametrize("status", ["planned", "completed"])
@pytest.mark.contract("CAP-DLV-delivery-workflows#explicit-task-authorization")
def test_legacy_intent_records_remain_readable_without_migration(
    synced_template: Path, tmp_path: Path, status: str
) -> None:
    root = tmp_path / "legacy"
    shutil.copytree(synced_template, root)
    created = _devkit(
        "workflow", "new", "legacy", "--workflow", "sdd-spec-feature", "--date", "2026-01-15", "-w", str(root)
    )
    assert created.returncode == 0, created.stderr
    unit = root / "specs/2026-01/20260115-legacy"
    anchor = unit / "spec.md"
    anchor.write_text(
        f'---\nid: SPEC-legacy\ntitle: Legacy\nsummary: "Validate historical workflow records."\nstatus: {status}\n'
        "workflow: sdd-spec-feature\nrelated_capabilities: []\nrelated_usecases: []\n---\n"
        "# Legacy\n\n## Acceptance Criteria\n\n### [AC-01] Historical records remain readable\n"
        "- **Given** an authorized task\n- **When** evaluated\n- **Then** historical records remain readable\n"
    )
    (unit / "plan.md").write_text(
        "---\nid: PLAN-legacy\nspec: SPEC-legacy\n---\n# Legacy plan\nRetain historical records.\n"
    )
    mark = "x" if status == "completed" else " "
    (unit / "tasks.md").write_text(
        "---\nid: TASKS-legacy\nspec: SPEC-legacy\nplan: PLAN-legacy\n---\n# Tasks\n"
        f"- [{mark}] Validate historical records\n  - **_Boundary**: `specs/2026-01/20260115-legacy/`\n"
        "  - _Requirements: AC-01_\n"
    )
    reconcile_status = "resolved" if status == "completed" else "pending"
    (unit / "reconcile.md").write_text(
        f"---\nreconcile_id: REC-legacy\nstatus: {reconcile_status}\ntargets: []\n---\n"
        "No Living Spec contract changes in this compatibility fixture.\n"
    )
    directory = unit / "decisions"
    directory.mkdir(exist_ok=True)
    record = directory / "01-gate-plan-intent.yaml"
    record.write_text(
        "request: gate:plan-intent\nkind: approve\naction: accept\nworkflow: sdd-spec-feature\n"
        "stage: intent\nby: user\nat: '2026-01-15T00:00:00Z'\n"
    )
    before = record.read_bytes()
    result = _devkit("workflow", "next", "--unit", str(unit), "-w", str(root), "--format", "json")
    assert result.returncode == 0, result.stdout + result.stderr
    payload = json.loads(result.stdout)
    assert not payload["errors"] and not payload["blocked"]
    assert not any(item["id"] == "gate:plan-intent" for item in payload["requests"])
    checked = _devkit("rules", "check", str(unit), "-w", str(root), "--format", "json")
    assert checked.returncode == 0, checked.stdout + checked.stderr
    assert record.read_bytes() == before


@pytest.mark.contract("CAP-DLV-workflow-orchestration#gates-are-enforced-by-policy-not-prose")
def test_custom_workflow_gate_is_still_requested(synced_template: Path, tmp_path: Path) -> None:
    root = tmp_path / "custom"
    shutil.copytree(synced_template, root)
    definition = root / ".devkit/workflows/custom.md"
    definition.parent.mkdir(exist_ok=True)
    definition.write_text(
        "---\nid: custom\ntitle: Custom\nstatus: active\nschema_version: 1\n"
        "layout: {work_dir: specs, unit_path: '{slug}', anchor: spec.md}\n"
        "stages:\n  - id: intent\n    name: Custom authorization\n    human_gate: custom-authorization\n"
        "    entry: []\n    exit: [anchor-exists]\n    artifacts: [spec.md]\n    skills: []\n"
        "    role: developer\n    isolation: none\n    returns: []\n---\n"
    )
    created = _devkit("workflow", "new", "custom", "--workflow", "custom", "-w", str(root))
    assert created.returncode == 0, created.stderr
    result = _devkit("workflow", "next", "--unit", "specs/custom", "-w", str(root))
    assert result.returncode == 0, result.stdout + result.stderr
    assert "[REQUEST: id=gate:custom-authorization" in result.stdout


@pytest.mark.contract("CAP-DLV-delivery-workflows#explicit-task-authorization")
def test_intake_and_prerequisite_overrides_need_no_intent_record() -> None:
    classification = raw("skills/spec/references/classification.md")
    pickup = raw("skills/spec-next/references/next-work.md")
    assert "draft and its intent record" not in classification
    assert_rule(classification, "create no intent approval record")
    assert_rule(pickup, "record the override", "proposal Planning decisions or `spec.md`")
    assert "intent decision" not in flat(pickup)


def test_classification_names_no_opt_in_bundle_and_envelope_md_owns_the_kind_list() -> None:
    classification = raw("skills/spec/references/classification.md")
    assert "sweep" not in classification
    assert "maintenance" not in classification
    assert_rule(classification, "findings the user agreed after a review", "ordinary `task-kind`")
    envelope = raw("skills/spec/references/envelope.md")
    assert_rule(envelope, "`kind` is `scout | challenger | review | reverify | reconcile-check | worker")
    assert_rule(envelope, "`devkit workflow envelope --help`", "`new --kind` writes the rest")


@pytest.mark.parametrize("workflow", WORKFLOWS)
@pytest.mark.contract("CAP-DLV-delivery-workflows#exception-stage")
def test_every_workflow_has_the_out_of_band_exception_stage_on_human_checks(workflow: str) -> None:
    data = _definition(workflow)
    [stage] = [s for s in data["stages"] if s.get("exception")]  # type: ignore[union-attr]
    assert stage["id"] == "exception" and stage["human_gate"] is False
    assert stage["entry"] == ["exception-raised"] and stage["exit"] == ["exception-handled"]
    classes = {check["name"]: check["class"] for check in data["checks"]}  # type: ignore[union-attr]
    assert classes["exception-raised"] == classes["exception-handled"] == "human"
    assert "exception" not in data["gates"]  # type: ignore[operator]


@pytest.mark.parametrize("workflow", ["sdd-spec-feature", "sdd-spec-bugfix"])
@pytest.mark.contract("CAP-DLV-delivery-workflows#dev-integration-is-per-integration-unit")
def test_dev_integration_is_asked_once_the_final_change_report_holds(workflow: str) -> None:
    data = _definition(workflow)
    stages = {s["id"]: s for s in data["stages"]}  # type: ignore[union-attr]
    order = list(stages)
    [approval] = [s for s in stages.values() if s["human_gate"] == "dev-integration"]
    # No exit checks of its own: the gate is the only thing the stage waits for.
    assert approval["exit"] == []
    # Current exactly when the final change report holds, after review and reconciliation.
    assert approval["entry"] == stages["final-change-report"]["exit"]
    assert order.index("review-refine") < order.index("living-spec-draft") < order.index(approval["id"])
    assert order.index("final-change-report") + 1 == order.index(approval["id"])
    assert data["gates"]["dev-integration"]["policies"] == ["ask", "auto"]  # type: ignore[index]


@pytest.mark.contract("CAP-HARN-agent-guidance#skill-names")
def test_development_preserves_both_approaches_skill_names() -> None:
    skills = sorted(path for path in (BUNDLE / "skills").iterdir() if path.is_dir() and path.name != "__pycache__")
    assert {"spec", "adaptive-dev", "steer"} <= {path.name for path in skills}
    for path in skills:
        assert re.fullmatch(r"spec(-[a-z0-9]+(-[a-z0-9]+)*)?|adaptive-dev|steer", path.name), path.name
        frontmatter = yaml.safe_load(raw(f"skills/{path.name}/SKILL.md").split("---\n", 2)[1])
        assert frontmatter["name"] == path.name


@pytest.mark.contract("CAP-DLV-workflow-orchestration#agent-neutral")
def test_the_entry_skills_are_the_same_bytes_for_every_host(synced_template: Path) -> None:
    names = ("devkit-workflow", *(path.name for path in (BUNDLE / "skills").iterdir() if path.is_dir()))
    projected = [name for name in names if (synced_template / f".claude/skills/{name}/SKILL.md").is_file()]
    assert {"devkit-workflow", "spec", "adaptive-dev", "steer"} <= set(projected)
    for name in projected:
        # Claude's native invocation setting is the one per-host difference; distribution owns it.
        claude = (synced_template / f".claude/skills/{name}/SKILL.md").read_bytes()
        neutral = claude.replace(b"\ndisable-model-invocation: true\n", b"\n", 1)
        assert (synced_template / f".agents/skills/{name}/SKILL.md").read_bytes() == neutral, name


def test_a_session_may_author_planned_direction_in_the_doc_first_lane() -> None:
    """SPEC-decouple-planned-rule-markers AC-09: the constitution and the session workflow keep a needed Living Spec
    change at `spec` depth except planned direction that changes no production code."""
    tokens = (
        "doc-first lane",
        "no production code change",
        "add, edit or delete `[planned]` rules of capability and invariant documents",
        "`replaces` replacements included",
        "create or edit `status: planned` documents",
        "nothing but `[planned]` rules in a document of another status",
        "a planned rule in the `model` list of a model's manifest is excluded",
        "removing a `[planned]` marker",
    )
    assert_rule(raw("context/sdd.md"), "a needed living spec change raises it to `spec`", *tokens)
    assert_rule(raw("workflows/sdd-session-feature.md"), "raises the depth to `spec`", *tokens)


def test_planned_direction_names_no_work_and_is_implemented_only_when_scoped() -> None:
    """SPEC-decouple-planned-rule-markers AC-09: the base convention names no work item in a planned rule."""
    constitution = raw("context/sdd.md")
    assert "[planned: <PROP or SPEC ID>]" not in constitution and "the proposal or spec it names" not in constitution
    assert_rule(constitution, "`docs/` is the living spec", "marked `[planned]`", "`status: planned`")
    assert_rule(
        constitution,
        "a `[planned]` rule names no work item",
        "`status: planned` document",
        "only when the current task's scope or acceptance criteria name it",
    )


@pytest.mark.contract(
    "CAP-HARN-agent-guidance#planned-direction-reading",
    "CAP-HARN-agent-guidance#runtime-behavior-check",
)
def test_constitution_reads_planned_direction_as_intended_and_checks_live_behavior() -> None:
    """SPEC-living-spec-guidance-cleanup AC-01: planned direction is never live behavior; liveness is checked."""
    constitution = raw("context/sdd.md")
    assert_rule(
        constitution,
        "a `[planned]` rule",
        "`status: planned` document",
        "intended direction",
        "never as live runtime behavior",
        "`active` document other than a capability or invariant document is current state",
    )
    assert_rule(
        constitution,
        "depends on whether documented behavior is live",
        "the code",
        "`entrypoints`",
        "`devkit docs show <id>`",
    )


@pytest.mark.parametrize("asset", ["skills/spec-plan/SKILL.md", "roles/challenger.md", "roles/code-reviewer.md"])
def test_roles_point_at_the_constitution_for_planned_direction(asset: str) -> None:
    """SPEC-living-spec-guidance-cleanup AC-02: roles point at the constitution instead of restating the reading."""
    text = raw(asset)
    assert_rule(text, "planned rules and `status: planned` documents", "living spec and scope section directs")
    assert "never as live runtime behavior" not in text


def test_a_close_finds_legacy_planned_rules_with_rg() -> None:
    """SPEC-decouple-planned-rule-markers AC-09: supersede and abandon delete legacy rules found by `rg`, never by
    `devkit docs refs`; otherwise a close changes no capability or invariant document."""
    close = raw("skills/spec/references/depth-and-close.md")
    assert "refs PROP-" not in close
    assert_rule(
        close,
        "a close changes no capability or invariant document except legacy planned rules",
        "supersede or abandon",
        "abandon of a spec",
        "`rg -n '\\[planned: (prop|spec)-<slug>\\]' docs/`",
    )


@pytest.mark.contract("CAP-DLV-delivery-workflows#spec-sync-settles-planned-direction-in-its-targets")
def test_spec_sync_keeps_the_name_of_a_replacement_that_a_model_represents() -> None:
    sync = raw("skills/spec-sync/SKILL.md")
    assert_rule(
        sync,
        "give the replacement the replaced rule's name unless the change intends a new one",
        "exception: a replacement that a model represents keeps its own name",
        "the citations of the old rule move to it",
    )
    assert_rule(sync, "write each `target-docs.md` rule draft", "owner document, capability or invariant")


def test_spec_sync_runs_the_model_of_a_changed_rule_before_the_reconcile_resolves() -> None:
    assert_rule(
        raw("skills/spec-sync/SKILL.md"),
        "changes a rule that a model represents",
        "carry the change into the model",
        "`devkit docs model check <inv id>` until it passes",
        "before step 6 resolves the record",
    )
