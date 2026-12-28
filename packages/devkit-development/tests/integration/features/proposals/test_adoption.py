"""SDD claims a published neutral source only through explicit guarded adoption."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
import yaml
from click.testing import CliRunner
from devkit.advisory import AdvisoryError
from devkit_core.core.frontmatter import parse
from devkit_dist.cli import cli
from spec_support.proposals import MONTH, PROPOSAL_WORKFLOW, STAMP, TODAY, accept, record_acceptance, write_workflow
from spec_support.scope import git, write

from devkit_spec.base.errors import ProposalExistsError, ProposalInvalidError
from devkit_spec.features.proposals import AcceptProposalUseCase, CreateProposalUseCase, handoff_proposal
from devkit_spec.features.proposals.services import adoption
from devkit_spec.features.proposals.usecases.backlog import CheckBacklogUseCase
from devkit_spec.features.proposals.usecases.scaffold import CreateProposalDecisionUseCase
from devkit_spec.features.proposals.usecases.specs import create_spec

TASK = {"task_id": "task-7", "approach": "sdd", "origin": "/spec"}
REQUEST = {"mode": "continue", "task_id": "task-7", "state": "active", "evidence": [TASK]}
CONTEXT = json.dumps(REQUEST)
BUNDLE = "docs/work/proposals/PROP-cancel"
QUEUED = """---
id: PROP-cancel
aliases: [PROP-stop]
title: Cancel import
summary: Let users stop large imports.
created_at: 2026-12-22
status: queued
approach: unassigned
namespace: api
priority: critical
depends_on: [SPEC-import]
---

# [PROP-cancel] Cancel import

## Request

Cancel [large imports](materials/import.md).

### Keep
Preserve completed rows.

## Rationale

Free the worker sooner.
"""


def _commit(root: Path) -> str:
    git(root, "add", "-A")
    git(root, "commit", "-qm", "queue")
    return git(root, "rev-parse", "HEAD")


@pytest.fixture
def queued(workspace: Path) -> Path:
    git(workspace, "init", "-q", "-b", "main")
    write(
        workspace,
        ".devkit/config.toml",
        '[development]\napproach="adaptive-dev"\n[[tool.docs.namespaces]]\nname="api"\npath="services/api"\n',
    )
    (workspace / "services/api").mkdir(parents=True)
    write(
        workspace,
        "docs/work/roadmap/MS-first.md",
        "---\nid: MS-first\nstatus: planned\nproposals: [PROP-cancel]\n---\n",
    )
    write(workspace, "specs/2026-12/20261201-import/spec.md", "---\nid: SPEC-import\nstatus: completed\n---\n")
    write(workspace, f"{BUNDLE}/materials/import.md", "A test case.\n")
    write(workspace, f"{BUNDLE}/feedback/retry.md", "---\nid: FB-retry\ntitle: Retry\nstatus: open\n---\n")
    write(workspace, f"{BUNDLE}/proposal.md", QUEUED)
    _commit(workspace)
    return workspace


def _files(root: Path) -> dict[str, bytes]:
    bundle = root / BUNDLE
    return {path.relative_to(bundle).as_posix(): path.read_bytes() for path in bundle.rglob("*") if path.is_file()}


def _adopt(root: Path) -> None:
    CreateProposalUseCase().execute(root, "cancel", from_queue=True, task_kind="feature", task_context=CONTEXT)


def test_queued_owner_and_milestone_survive_a_grouped_move(queued: Path) -> None:
    for kind in ("proposals", "roadmap"):
        (queued / "docs/work" / kind).rename(queued / "docs" / kind)
    _commit(queued)
    for kind in ("proposals", "roadmap"):
        (queued / "docs" / kind).rename(queued / "docs/work" / kind)
    source = _commit(queued)
    write_workflow(queued, "sdd-proposal", PROPOSAL_WORKFLOW)
    _adopt(queued)
    bundle = queued / "docs/work/proposals/PROP-cancel"
    assert yaml.safe_load((bundle / "materials/pickup.yaml").read_text())["source"] == source
    assert "workflow: sdd-proposal" in (bundle / "proposal.md").read_text()
    assert not (queued / "docs/proposals/PROP-cancel").exists()
    assert "proposals: [PROP-cancel]" in (queued / "docs/work/roadmap/MS-first.md").read_text()
    assert "milestone" not in (bundle / "proposal.md").read_text()


def test_cli_adopts_the_same_bundle_with_recoverable_evidence(queued: Path) -> None:
    before = _files(queued)
    source = git(queued, "rev-parse", "HEAD")
    write_workflow(queued, "sdd-proposal", PROPOSAL_WORKFLOW)
    result = CliRunner().invoke(
        cli,
        [
            "spec",
            "proposal",
            "new",
            "cancel",
            "--from-queue",
            "--task-kind",
            "bugfix",
            "--task-context",
            CONTEXT,
            "-w",
            str(queued),
            "--format",
            "json",
        ],
    )
    assert result.exit_code == 0 and result.stderr == "", result.output
    output = json.loads(result.stdout)
    assert output["id"] == "PROP-cancel" and output["dir"] == BUNDLE and output["namespace"] == "api"
    assert output["workflow"] == "sdd-proposal" and output["next_command"].endswith(f"--unit {BUNDLE}")
    after = _files(queued)
    evidence = yaml.safe_load(after.pop("materials/pickup.yaml"))
    assert evidence == {
        "proposal": "PROP-cancel",
        "aliases": ["PROP-stop"],
        "project": source,
        "source": source,
        "namespace": "api",
        "task": TASK,
        "goal": "Cancel [large imports](materials/import.md).\n\n### Keep\nPreserve completed rows.",
        "rationale": "Free the worker sooner.",
        "links": ["materials/import.md"],
        "priority": "critical",
        "paths": {name: name for name in before},
    }
    parsed = parse(after.pop("proposal.md").decode())
    original = parse(before.pop("proposal.md").decode())
    assert after == before and parsed.body == original.body
    data = parsed.data
    assert data and "approach" not in data and data["status"] == "draft"
    assert data["workflow"] == "sdd-proposal" and data["task_kind"] == "bugfix"
    assert data["planning_effort"] == data["dev_effort"] == "medium"
    assert original.data
    for key in original.data.keys() - {"approach", "status"}:
        assert data[key] == original.data[key]
    with pytest.raises(ProposalInvalidError):
        CheckBacklogUseCase().execute(queued, "cancel")
    _commit(queued)
    assert CheckBacklogUseCase().execute(queued, "cancel").status == "draft"
    with pytest.raises(ProposalInvalidError):
        _adopt(queued)


def test_new_proposal_checks_generated_header(workspace: Path) -> None:
    text = PROPOSAL_WORKFLOW.replace("stages:", "binding_exclusions: {status: [draft]}\nstages:")
    write_workflow(workspace, "sdd-proposal", text)
    with pytest.raises(AdvisoryError) as error:
        CreateProposalUseCase().execute(workspace, "cancel", task_context=CONTEXT)
    assert error.value.code == "WORKFLOW_NOT_BINDABLE"
    assert not (workspace / BUNDLE).exists()


def _exclude_planned(root: Path) -> None:
    definition = write_workflow(root, "sdd-spec-feature")
    definition.write_text(definition.read_text().replace("stages:", "binding_exclusions: {status: [planned]}\nstages:"))


def test_new_spec_rejects_a_workflow_for_another_anchor(workspace: Path) -> None:
    write_workflow(workspace, "sdd-proposal", PROPOSAL_WORKFLOW)
    with pytest.raises(AdvisoryError) as error:
        create_spec(workspace, "cancel", workflow="sdd-proposal", day=TODAY, task_context=CONTEXT)
    assert error.value.code == "WORKFLOW_NOT_BINDABLE"
    assert not (workspace / f"specs/{MONTH}/{STAMP}-cancel").exists()


def test_new_spec_checks_generated_header(workspace: Path) -> None:
    _exclude_planned(workspace)
    with pytest.raises(AdvisoryError) as error:
        create_spec(workspace, "cancel", day=TODAY, task_context=CONTEXT)
    assert error.value.code == "WORKFLOW_NOT_BINDABLE"
    assert not (workspace / f"specs/{MONTH}/{STAMP}-cancel").exists()


def test_handoff_checks_generated_header_before_moving_anything(queued: Path) -> None:
    write_workflow(queued, "sdd-proposal", PROPOSAL_WORKFLOW)
    _exclude_planned(queued)
    _adopt(queued)
    anchor = queued / BUNDLE / "proposal.md"
    accept(anchor)
    record_acceptance(anchor)
    _commit(queued)
    git(queued, "switch", "-qc", "dev-cancel")
    before = _files(queued)
    with pytest.raises(AdvisoryError) as error:
        handoff_proposal(queued, "cancel", today=TODAY, task_context=CONTEXT)
    assert error.value.code == "WORKFLOW_NOT_BINDABLE"
    assert _files(queued) == before
    assert not (queued / f"specs/{MONTH}/{STAMP}-cancel").exists()


def test_handoff_carries_the_original_claim_and_open_feedback(queued: Path) -> None:
    write_workflow(queued, "sdd-proposal", PROPOSAL_WORKFLOW)
    write_workflow(queued, "sdd-spec-feature")
    _adopt(queued)
    _commit(queued)
    bundle = queued / BUNDLE
    evidence = (bundle / "materials/pickup.yaml").read_bytes()
    feedback = (bundle / "feedback/retry.md").read_bytes()
    accept(bundle / "proposal.md")
    record_acceptance(bundle / "proposal.md")
    _commit(queued)
    git(queued, "switch", "-qc", "dev-cancel")
    result = handoff_proposal(queued, "cancel", today=TODAY, task_context=CONTEXT)
    assert result.materials is not None
    assert result.materials == f"docs/decisions/materials/{MONTH}/{STAMP}-cancel"
    assert (queued / result.materials / "pickup.yaml").read_bytes() == evidence
    assert (queued / result.dir / "feedback/retry.md").read_bytes() == feedback
    assert not bundle.exists()


@pytest.mark.parametrize(
    "extra",
    [
        ["--task-kind", "feature"],
        ["--task-context", CONTEXT],
        ["--task-context", CONTEXT, "--task-kind", "feature", "--with-target-docs"],
        ["--task-context", CONTEXT, "--task-kind", "feature", "--title", "New title"],
        ["--task-context", json.dumps({**REQUEST, "task_id": "another"}), "--task-kind", "feature"],
    ],
)
def test_cli_rejects_missing_evidence_and_combined_options(queued: Path, extra: list[str]) -> None:
    write_workflow(queued, "sdd-proposal", PROPOSAL_WORKFLOW)
    before = _files(queued)
    result = CliRunner().invoke(cli, ["spec", "proposal", "new", "cancel", "--from-queue", "-w", str(queued), *extra])
    assert result.exit_code == 2 and _files(queued) == before


@pytest.mark.parametrize("mode", ["missing", "wrong-anchor", "excluded"])
def test_requires_a_bindable_projected_anchor_before_any_write(queued: Path, mode: str) -> None:
    if mode == "wrong-anchor":
        write_workflow(queued, "sdd-proposal", PROPOSAL_WORKFLOW.replace("proposal.md", "other.md"))
    if mode == "excluded":
        text = PROPOSAL_WORKFLOW.replace("stages:", "binding_exclusions: {status: [draft]}\nstages:")
        write_workflow(queued, "sdd-proposal", text)
    before = _files(queued)
    with pytest.raises(AdvisoryError) as error:
        _adopt(queued)
    assert error.value.code == ("WORKFLOW_NOT_BINDABLE" if mode == "excluded" else "SPEC_PROPOSAL_WORKFLOW_INVALID")
    assert _files(queued) == before


@pytest.mark.parametrize(
    "case", ["stripped", "uncommitted", "alias", "pickup", "symlink", "support", "workflow", "gate"]
)
def test_conflicting_sources_stay_untouched(queued: Path, case: str) -> None:
    write_workflow(queued, "sdd-proposal", PROPOSAL_WORKFLOW)
    anchor = queued / BUNDLE / "proposal.md"
    if case == "stripped":
        anchor.write_text(QUEUED.replace("queued\napproach: unassigned", "draft\nworkflow: sdd-proposal"))
        _commit(queued)
        anchor.write_text(QUEUED)
        _commit(queued)
    elif case == "uncommitted":
        anchor.write_text(QUEUED + "New terms.\n")
    elif case == "alias":
        write(queued, "specs/2026-12/20261202-stop/spec.md", "---\nid: SPEC-stop\nstatus: returned\n---\n")
    elif case == "pickup":
        write(queued, f"{BUNDLE}/materials/pickup.yaml", "old: evidence\n")
    elif case == "symlink":
        (anchor.parent / "extra").symlink_to(anchor)
    elif case == "support":
        write(queued, f"{BUNDLE}/materials/import.md", "changed")
    elif case == "workflow":
        anchor.write_text(QUEUED.replace("status: queued", "status: queued\nworkflow: null"))
        _commit(queued)
    else:
        write(queued, f"{BUNDLE}/decisions/gate.yaml", "gate: plan-accept\n")
        _commit(queued)
    before = _files(queued)
    with pytest.raises(AdvisoryError):
        _adopt(queued)
    assert _files(queued) == before


@pytest.mark.parametrize("status", ["queued", "draft"])
def test_other_mutations_refuse_neutral_or_contradictory_ownership(queued: Path, status: str) -> None:
    anchor = queued / BUNDLE / "proposal.md"
    anchor.write_text(QUEUED.replace("status: queued", f"status: {status}"))
    before = _files(queued)
    with pytest.raises(ProposalInvalidError):
        CreateProposalUseCase().execute(queued, "cancel", with_target_docs=True, task_context=CONTEXT)
    with pytest.raises(ProposalInvalidError):
        CreateProposalDecisionUseCase().execute(queued, "cancel", "Decide", task_context=CONTEXT)
    with pytest.raises(ProposalInvalidError):
        AcceptProposalUseCase().execute(queued, "cancel", by="user", direct=True, note="agreed", task_context=CONTEXT)
    with pytest.raises(AdvisoryError):
        CheckBacklogUseCase().execute(queued, "cancel")
    assert _files(queued) == before


def test_physical_package_source_never_creates_a_duplicate(queued: Path) -> None:
    package = queued / "docs/packages/api/work/proposals/PROP-cancel"
    package.parent.mkdir(parents=True)
    (queued / BUNDLE).rename(package)
    _commit(queued)
    write_workflow(queued, "sdd-proposal", PROPOSAL_WORKFLOW)
    with pytest.raises(ProposalExistsError):
        _adopt(queued)
    with pytest.raises(ProposalExistsError):
        CreateProposalUseCase().execute(queued, "cancel", task_context=CONTEXT)
    assert not (queued / "docs/proposals/PROP-cancel").exists() and (package / "proposal.md").read_text() == QUEUED


def test_manual_acceptance_cannot_retire_a_committed_neutral_request(queued: Path) -> None:
    write_workflow(queued, "sdd-spec-feature")
    git(queued, "switch", "-qc", "dev-cancel")
    anchor = queued / BUNDLE / "proposal.md"
    anchor.write_text(QUEUED.replace("queued\napproach: unassigned", "accepted"))
    before = _files(queued)
    with pytest.raises(ProposalInvalidError, match="committed source"):
        handoff_proposal(queued, "cancel", today=TODAY, task_context=CONTEXT)
    assert _files(queued) == before
    assert not (queued / f"specs/{MONTH}/{STAMP}-cancel").exists()


def test_unpublished_manual_conversion_does_not_authorize_a_formal_edit(queued: Path) -> None:
    anchor = queued / BUNDLE / "proposal.md"
    anchor.write_text(QUEUED.replace("queued\napproach: unassigned", "draft\nworkflow: sdd-proposal"))
    before = _files(queued)
    with pytest.raises(ProposalInvalidError):
        CreateProposalDecisionUseCase().execute(queued, "cancel", "Decide", task_context=CONTEXT)
    assert _files(queued) == before


def test_failed_anchor_write_removes_only_new_evidence(queued: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    write_workflow(queued, "sdd-proposal", PROPOSAL_WORKFLOW)
    before = _files(queued)

    def fail(*_: object) -> None:
        raise OSError("write failed")

    monkeypatch.setattr(adoption, "atomic_write_text", fail)
    with pytest.raises(OSError, match="write failed"):
        _adopt(queued)
    assert _files(queued) == before


@pytest.mark.parametrize("ref", ["refs/heads/plan-cancel", "refs/remotes/origin/dev-stop"])
def test_adoption_ignores_branch_names(queued: Path, ref: str) -> None:
    write_workflow(queued, "sdd-proposal", PROPOSAL_WORKFLOW)
    git(queued, "update-ref", ref, "HEAD")
    _adopt(queued)
    assert "status: draft" in (queued / BUNDLE / "proposal.md").read_text()


@pytest.mark.parametrize("name", ["materials/import.md", "materials/extra.md", "proposal.md"])
def test_adoption_rechecks_bundle(queued: Path, name: str, monkeypatch: pytest.MonkeyPatch) -> None:
    write_workflow(queued, "sdd-proposal", PROPOSAL_WORKFLOW)
    apply = adoption.Adoption.apply

    def changed(self: adoption.Adoption, root: Path, anchor: Path) -> None:
        (anchor.parent / name).write_text("new edit")
        apply(self, root, anchor)

    monkeypatch.setattr(adoption.Adoption, "apply", changed)
    before = _files(queued)
    with pytest.raises(ProposalInvalidError, match="changed during adoption"):
        _adopt(queued)
    assert _files(queued) == {**before, name: b"new edit"}


def test_adoption_preserves_edited_evidence_on_failure(queued: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    write_workflow(queued, "sdd-proposal", PROPOSAL_WORKFLOW)
    pickup = queued / BUNDLE / "materials/pickup.yaml"

    def fail(*_: object) -> None:
        pickup.write_text("new evidence")
        raise OSError("write failed")

    monkeypatch.setattr(adoption, "atomic_write_text", fail)
    with pytest.raises(OSError, match="write failed"):
        _adopt(queued)
    assert pickup.read_text() == "new evidence"


def test_adoption_does_not_replace_concurrent_pickup(queued: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    write_workflow(queued, "sdd-proposal", PROPOSAL_WORKFLOW)
    apply = adoption.Adoption.apply

    def changed(self: adoption.Adoption, root: Path, anchor: Path) -> None:
        (anchor.parent / "materials/pickup.yaml").write_text("other pickup")
        apply(self, root, anchor)

    monkeypatch.setattr(adoption.Adoption, "apply", changed)
    before = _files(queued)
    with pytest.raises(ProposalInvalidError, match="pickup evidence"):
        _adopt(queued)
    assert _files(queued) == {**before, "materials/pickup.yaml": b"other pickup"}
