"""The policy CLI and mutation guard validate the same continuation without changing the checkout."""

import json
from pathlib import Path

import pytest
from click.testing import CliRunner, Result
from devkit.advisory import AdvisoryError
from devkit_dist.cli import cli
from spec_support.types import Write

from devkit_spec.features.policy import LifecycleInactiveError, require_sdd
from devkit_spec.features.policy.usecases.inspect import InspectPolicyUseCase

SDD = {"task_id": "api7", "approach": "sdd", "origin": "/spec"}
ADAPTIVE = {"task_id": "api7", "approach": "adaptive-dev", "origin": "/adaptive-dev"}
ACTIVE = {"mode": "continue", "task_id": "api7", "state": "active", "evidence": [SDD, SDD]}


def _policy(root: Path, *args: str) -> Result:
    return CliRunner().invoke(cli, ["spec", "policy", "-w", str(root), *args])


@pytest.mark.parametrize("default", [None, "sdd", "adaptive-dev"])
@pytest.mark.parametrize("task", [SDD, ADAPTIVE])
def test_project_and_task_approaches_are_independent(
    workspace: Path, write: Write, default: str | None, task: dict[str, str]
) -> None:
    if default:
        write(".devkit/config.toml", f'[development]\napproach = "{default}"\n')
    source = ".devkit/config.toml" if default else "default"
    original = {p: p.read_bytes() for p in workspace.rglob("*") if p.is_file()}
    request = ACTIVE | {"evidence": [task, task]}
    context = json.dumps(request, indent=2)
    args = ("--task-context", context)
    plain = _policy(workspace)
    text = _policy(workspace, *args)
    assert plain.exit_code == text.exit_code == 0
    lines = text.stdout.splitlines()
    assert lines[0] == f"[DEVELOPMENT_APPROACH: approach={default or 'sdd'} source={source}]"
    assert lines.pop(1) == f"[TASK_APPROACH: task_id=api7 approach={task['approach']} origin={task['origin']}]"
    assert lines == plain.stdout.splitlines()

    payload = json.loads(_policy(workspace, *args, "--format", "json").stdout)
    policy, notices = InspectPolicyUseCase().execute(workspace, task_context=context)
    assert not notices and payload == policy | {"notices": []}
    assert payload.pop("task") == task
    assert payload["development"] == {"approach": default or "sdd", "source": source}
    assert payload == json.loads(_policy(workspace, "--format", "json").stdout)
    if task == SDD:
        assert require_sdd(workspace, task_context=context) == json.dumps(
            request, separators=(",", ":"), sort_keys=True
        )
    else:
        with pytest.raises(LifecycleInactiveError):
            require_sdd(workspace, task_context=context)
    if default == "adaptive-dev":
        with pytest.raises(LifecycleInactiveError):
            require_sdd(workspace)
    else:
        assert require_sdd(workspace) is None
    assert {p: p.read_bytes() for p in workspace.rglob("*") if p.is_file()} == original


@pytest.mark.parametrize(
    "context,code",
    [
        ("", "ARGUMENT_INVALID"),
        ("null", "ARGUMENT_INVALID"),
        ('{"mode":"new","task_id":"api7","entry":"/spec"}', "ARGUMENT_INVALID"),
        ('{"mode":"new",' + json.dumps(ACTIVE)[1:], "ARGUMENT_INVALID"),
        (json.dumps(ACTIVE).replace('"origin":', '"origin":"/adaptive-dev","origin":'), "ARGUMENT_INVALID"),
        (json.dumps(ACTIVE | {"state": "finished"}), "TASK_APPROACH_UNRESOLVED"),
        (json.dumps(ACTIVE | {"task_id": "other"}), "TASK_APPROACH_UNRESOLVED"),
        (json.dumps(ACTIVE | {"entry": "/spec"}), "TASK_APPROACH_UNRESOLVED"),
        (json.dumps(ACTIVE | {"evidence": [SDD, ADAPTIVE]}), "TASK_APPROACH_UNRESOLVED"),
    ],
)
def test_continuation_errors_match_without_emitting_policy(workspace: Path, context: str, code: str) -> None:
    args = ("--task-context", context)
    text = _policy(workspace, *args)
    assert text.exit_code == 2 and not text.stdout and f"({code})" in text.stderr
    result = _policy(workspace, *args, "--format", "json")
    assert result.exit_code == 2 and not result.stderr
    with pytest.raises(AdvisoryError) as caught:
        require_sdd(workspace, task_context=context)
    assert caught.value.code == code
    assert json.loads(result.stdout) == {"error": caught.value.to_dict()}


@pytest.mark.parametrize(
    "config,code",
    [
        ('[development]\napproach="unknown"', "DEVELOPMENT_CONFIG_INVALID"),
        ('[workflow.approvals]\nplan-accept="off"', "SPEC_CONFIG_INVALID"),
        ('[tool.spec]\nworktree="unknown"', "SPEC_CONFIG_INVALID"),
        ("[worktree]\npull_request=false", "WORKTREE_CONFIG_INVALID"),
    ],
)
def test_checkout_policy_errors_precede_request_validation(
    workspace: Path, write: Write, config: str, code: str
) -> None:
    write(".devkit/config.toml", config + "\n")
    for context in ("{", '{"mode":"new","task_id":"api7"}', json.dumps(ACTIVE)):
        with pytest.raises(AdvisoryError) as caught:
            require_sdd(workspace, task_context=context)
        assert caught.value.code == code
        result = _policy(workspace, "--task-context", context, "--format", "json")
        assert result.exit_code == 2 and json.loads(result.stdout) == {"error": caught.value.to_dict()}


def test_repeated_context_cannot_hide_conflicts(workspace: Path) -> None:
    result = _policy(
        workspace,
        "--task-context",
        json.dumps(ACTIVE | {"evidence": [ADAPTIVE]}),
        "--task-context",
        json.dumps(ACTIVE),
        "--format",
        "json",
    )
    assert result.exit_code == 2 and json.loads(result.stdout)["error"]["code"] == "ARGUMENT_INVALID"
