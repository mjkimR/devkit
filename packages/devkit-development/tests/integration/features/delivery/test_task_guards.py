"""Exercise both adapters and public operations at the task continuation boundary."""

from __future__ import annotations

import json
from collections.abc import Callable
from functools import partial
from pathlib import Path

import pytest
from click.testing import CliRunner
from devkit.advisory import AdvisoryError
from devkit_dist.cli import cli
from spec_support.proposals import PROPOSAL_WORKFLOW, write_workflow
from spec_support.scope import git, write

from devkit_spec.features.delivery.usecases.handoff import HandoffProposalUseCase
from devkit_spec.features.delivery.usecases.native_handoff import HandoffUseCase, prepare
from devkit_spec.features.delivery.usecases.native_plan_accept import PlanAcceptUseCase
from devkit_spec.features.delivery.usecases.specs import CreateSpecUseCase
from devkit_spec.features.proposals import (
    AcceptProposalUseCase,
    CreateProposalUseCase,
    DirectAcceptProposalUseCase,
    create_spec,
    handoff_proposal,
)
from devkit_spec.features.proposals.usecases.scaffold import CreateProposalDecisionUseCase

SDD = {"task_id": "api7", "approach": "sdd", "origin": "/spec"}
ADAPTIVE = {"task_id": "api7", "approach": "adaptive-dev", "origin": "/adaptive-dev"}
REQUEST = {"mode": "continue", "task_id": "api7", "state": "active", "evidence": [SDD]}
ACTIVE = json.dumps(REQUEST)
DEFAULT = '[development]\napproach="adaptive-dev"\n'
COMMANDS = [
    "new api",
    "proposal new api",
    "proposal new existing --with-target-docs",
    "proposal padr existing decision",
    "proposal accept existing --by user --direct --note agreed",
    "proposal accept existing --by user --direct --check --note agreed",
    "proposal accept-plan existing --by user --mode accept_only",
    "proposal accept-plan existing --by user --mode accept_and_handoff --effort high",
    "proposal handoff existing",
    "proposal handoff existing --effort high",
]


def _operations(root: Path) -> list[Callable[..., object]]:
    return [
        partial(create_spec, root, "api"),
        partial(CreateSpecUseCase().execute, root, "api"),
        partial(CreateProposalUseCase().execute, root, "api"),
        partial(CreateProposalUseCase().execute, root, "existing", with_target_docs=True),
        partial(CreateProposalDecisionUseCase().execute, root, "existing", "decision"),
        partial(AcceptProposalUseCase().execute, root, "existing", by="user"),
        partial(DirectAcceptProposalUseCase().execute, root, "existing", by="user", direct=True, note="ok"),
        partial(DirectAcceptProposalUseCase().execute, root, "existing", by="user", direct=True, note="ok", check=True),
        partial(PlanAcceptUseCase(root).execute, "existing", mode="accept_only"),
        partial(PlanAcceptUseCase(root).execute, "existing", effort="high"),
        partial(handoff_proposal, root, "existing"),
        partial(HandoffProposalUseCase().execute, root, "existing"),
        partial(prepare, root, "existing"),
        partial(HandoffUseCase(root).execute, "existing", "high"),
    ]


def _files(root: Path) -> dict[Path, bytes | None]:
    # Includes raw index, refs, worktree registrations, scope, history and gate records.
    return {p: p.read_bytes() if p.is_file() else None for p in root.rglob("*")}


@pytest.mark.parametrize(
    "config,context,code",
    [
        (DEFAULT, None, "SPEC_LIFECYCLE_INACTIVE"),
        ("", json.dumps(REQUEST | {"evidence": [ADAPTIVE]}), "SPEC_LIFECYCLE_INACTIVE"),
        ('[development]\napproach="invalid"', ACTIVE, "DEVELOPMENT_CONFIG_INVALID"),
        ('[tool.spec]\nworktree="invalid"', "{", "SPEC_CONFIG_INVALID"),
        ("", "{", "ARGUMENT_INVALID"),
        ("", '{"mode":"new","task_id":"api7","entry":"/spec"}', "ARGUMENT_INVALID"),
        ("", ACTIVE.replace('"origin":', '"origin":"default","origin":'), "ARGUMENT_INVALID"),
        ("", json.dumps(REQUEST | {"state": "finished"}), "TASK_APPROACH_UNRESOLVED"),
        ("", json.dumps(REQUEST | {"evidence": [SDD, ADAPTIVE]}), "TASK_APPROACH_UNRESOLVED"),
        ("", json.dumps(REQUEST | {"entry": "/spec"}), "TASK_APPROACH_UNRESOLVED"),
    ],
)
def test_all_guarded_entrypoints_refuse_before_writes(tmp_path: Path, config: str, context: str | None, code: str):
    root = tmp_path / "repo"
    root.mkdir()
    git(root, "init", "-q", "-b", "main")
    write(root, ".devkit/config.toml", config)
    write(
        root,
        "docs/work/proposals/PROP-existing/proposal.md",
        "---\nid: PROP-existing\nworkflow: sdd-proposal\nstatus: draft\n---\n",
    )
    git(root, "add", "-A")
    git(root, "commit", "-qm", "fixture")
    before = _files(tmp_path)
    for operation in _operations(root):
        with pytest.raises(AdvisoryError) as error:
            operation(task_context=context)
        assert error.value.code == code, operation
        assert _files(tmp_path) == before
    options = ["--task-context", context] if context is not None else []
    for command in COMMANDS:
        result = CliRunner().invoke(cli, ["spec", *command.split(), *options, "-w", str(root), "--format", "json"])
        assert result.exit_code == 2 and not result.stderr, (command, result.output, result.exception)
        assert json.loads(result.stdout)["error"]["code"] == code
        assert _files(tmp_path) == before


def test_duplicate_cli_options_cannot_substitute_evidence(workspace: Path) -> None:
    before = _files(workspace)
    for command in COMMANDS:
        args = ["spec", *command.split(), "--task-context", "{", "--task-context", ACTIVE, "-w", str(workspace)]
        result = CliRunner().invoke(cli, [*args, "--format", "json"])
        assert result.exit_code == 2 and json.loads(result.stdout)["error"]["code"] == "ARGUMENT_INVALID"
        assert _files(workspace) == before


def test_identified_creation_requires_bindable_workflows(workspace: Path) -> None:
    before = _files(workspace)
    for operation, code in [
        (create_spec, "SPEC_WORKFLOW_INVALID"),
        (CreateProposalUseCase().execute, "SPEC_PROPOSAL_WORKFLOW_INVALID"),
    ]:
        with pytest.raises(AdvisoryError) as error:
            operation(workspace, "api", task_context=ACTIVE)
        assert error.value.code == code and error.value.fix is not None and "sync" in error.value.fix
        assert _files(workspace) == before


def test_an_adaptive_project_can_extend_accept_and_hand_off_one_sdd_draft(workspace: Path) -> None:
    write(workspace, ".devkit/config.toml", DEFAULT + '[workflow.approvals]\nplan-accept="auto"\n')
    write_workflow(workspace, "sdd-proposal", PROPOSAL_WORKFLOW)
    create = CreateProposalUseCase().execute
    draft = create(workspace, "api", task_context=ACTIVE)
    assert draft.workflow == "sdd-proposal"
    assert create(workspace, "api", with_target_docs=True, task_context=ACTIVE).target_docs
    decision = CreateProposalDecisionUseCase().execute(workspace, "api", "Use JSON", task_context=ACTIVE)
    assert (workspace / decision.path).is_file()
    accept = partial(
        DirectAcceptProposalUseCase().execute,
        workspace,
        "api",
        by="policy",
        direct=True,
        note="agreed",
        task_context=ACTIVE,
    )
    before = _files(workspace)
    assert accept(check=True).eligible
    assert _files(workspace) == before
    assert accept().decision
    before = _files(workspace)
    handoff = partial(HandoffProposalUseCase().execute, workspace, "api", task_context=ACTIVE)
    with pytest.raises(AdvisoryError) as missing:
        handoff()
    assert missing.value.code == "SPEC_PROPOSAL_WORKFLOW_INVALID"
    assert _files(workspace) == before
    write_workflow(workspace, "sdd-spec-feature")
    assert handoff().handoff.workflow == "sdd-spec-feature"


def test_planning_preview_checks_policy_in_the_source_checkout(tmp_path: Path) -> None:
    from unittest.mock import Mock

    from devkit_agt.features.integration.models.contracts import IntegrationContext

    from devkit_spec.features.delivery.usecases.native_plan_accept import _Acceptance

    base, source = tmp_path / "base", tmp_path / "plan"
    write(base, ".devkit/config.toml", DEFAULT)
    write(source, ".devkit/config.toml", '[tool.spec]\nworktree="invalid"\n')
    context = IntegrationContext(finish=Mock(path=str(source)))
    before = _files(tmp_path)
    with pytest.raises(AdvisoryError) as error:
        _Acceptance(base, "api", task_context=ACTIVE).preview(context)
    assert error.value.code == "SPEC_CONFIG_INVALID"
    assert _files(tmp_path) == before
