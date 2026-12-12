from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest
from click.testing import CliRunner, Result
from devkit_dist.cli import cli as devkit_cli
from spec_support.types import Write

from devkit_spec.base.errors import SpecConfigError
from devkit_spec.features.policy.services.config import SpecConfig, read_spec_config


def _policy(workspace: Path, *args: str) -> Result:
    return CliRunner().invoke(devkit_cli, ["spec", "policy", "-w", str(workspace), *args])


@pytest.mark.contract("CAP-CLI-agent-cli-toolkit#lazy-commands")
def test_policy_loads_only_its_command_in_a_fresh_process(workspace: Path) -> None:
    probe = """
import sys
from devkit_dist.cli import cli

cli.main(["spec", "policy", "-w", sys.argv[1]], prog_name="devkit", standalone_mode=False)
for name in sorted(sys.modules):
    if name.startswith("devkit_spec.features.") and name.endswith(".cli"):
        print(name)
"""
    result = subprocess.run([sys.executable, "-c", probe, str(workspace)], capture_output=True, text=True, check=True)
    assert result.stdout.startswith("[DEVELOPMENT_APPROACH:")
    assert [line for line in result.stdout.splitlines() if line.startswith("devkit_spec.")] == [
        "devkit_spec.features.policy.cli"
    ]


@pytest.mark.contract("CAP-DLV-project-policy#defaults", "CAP-DLV-project-policy#feedback-defaults")
def test_defaults(workspace: Path) -> None:
    result = _policy(workspace)
    assert result.exit_code == 0
    assert result.stdout.splitlines() == [
        "[DEVELOPMENT_APPROACH: approach=sdd source=default]",
        "[GATE_POLICY: plan-accept policy=ask source=default]",
        "[GATE_POLICY: proposal-handoff policy=ask source=default]",
        "[GATE_POLICY: dev-integration policy=ask source=default]",
        "[GIT_POLICY: worktree=auto pull_request=auto delete_branch=yes setup=-]",
        "[ROUTING_POLICY: depth_escalation=auto]",
        "[FEEDBACK_POLICY: capture=observed coverage=repo detail=standard reminder=contextual]",
    ]


def test_configured(workspace: Path, write: Write) -> None:
    write(
        ".devkit/config.toml",
        '[workflow.approvals]\ndev-integration = "auto"\nhandoff = "off"\n[workflow.stages]\ncollect-feedback = "off"\n'
        '[worktree]\npull_request = "required"\nsetup = "uv sync"\n[tool.spec]\nworktree = "required"\n'
        'depth_escalation = "ask"\n',
    )
    lines = _policy(workspace).stdout.splitlines()
    assert "[GATE_POLICY: dev-integration policy=auto source=config]" in lines
    assert "[GATE_POLICY: handoff policy=off source=config]" in lines
    assert "[STAGE_POLICY: collect-feedback state=off]" in lines
    assert lines[-3] == '[GIT_POLICY: worktree=required pull_request=required delete_branch=yes setup="uv sync"]'
    assert lines[-2] == "[ROUTING_POLICY: depth_escalation=ask]"
    assert lines[-1] == "[FEEDBACK_POLICY: capture=observed coverage=repo detail=standard reminder=contextual]"
    payload = json.loads(_policy(workspace, "--format", "json").stdout)
    assert payload["git"] == {
        "worktree": "required",
        "pull_request": "required",
        "delete_branch": True,
        "setup": "uv sync",
    }
    assert payload["stages_off"] == ["collect-feedback"]
    assert payload["routing"] == {"depth_escalation": "ask"}


@pytest.mark.parametrize("gate", ["plan-accept", "proposal-handoff", "dev-integration"])
@pytest.mark.parametrize("policy", ["ask", "auto"])
def test_main_approval_boundaries_accept_ask_and_auto(workspace: Path, write: Write, gate: str, policy: str) -> None:
    write(".devkit/config.toml", f'[workflow.approvals]\n{gate} = "{policy}"\n')
    result = _policy(workspace)
    assert result.exit_code == 0, result.stderr
    assert f"[GATE_POLICY: {gate} policy={policy} source=config]" in result.stdout


@pytest.mark.parametrize("gate", ["plan-accept", "proposal-handoff", "dev-integration"])
@pytest.mark.contract("CAP-DLV-project-policy#decision-boundaries-and-task-intent")
def test_main_approval_boundaries_cannot_be_skipped(workspace: Path, write: Write, gate: str) -> None:
    write(".devkit/config.toml", f'[workflow.approvals]\n{gate} = "off"\n')
    result = _policy(workspace)
    assert result.exit_code == 2 and "SPEC_CONFIG_INVALID" in result.stderr
    # The fix never cites a command that fails on the same malformed table.
    assert "spec policy" not in result.stderr


def test_a_key_for_no_gate_warns_and_is_not_listed(workspace: Path, write: Write) -> None:
    write(".devkit/config.toml", '[workflow.approvals]\nexception = "auto"\n')
    result = _policy(workspace)
    assert result.exit_code == 0 and "GATE_POLICY: exception" not in result.stdout
    assert "(SPEC_APPROVAL_KEY_IGNORED)" in result.stderr
    data = json.loads(_policy(workspace, "--format", "json").stdout)
    assert "exception" not in data["approvals"] and data["notices"][0]["code"] == "SPEC_APPROVAL_KEY_IGNORED"
    assert data["notices"][0]["advisory"]["target_files"] == [".devkit/config.toml"]
    assert _policy(workspace, "--strict").exit_code == 1


@pytest.mark.parametrize(
    "table",
    ['worktree = "yes"', "worktree = true", "worktree = false", 'depth_escalation = "never"', "other = 1", "spec = 1"],
)
@pytest.mark.contract("CAP-DLV-project-policy#strict-table")
def test_malformed_tool_spec(workspace: Path, write: Write, table: str) -> None:
    body = f"[tool.spec]\n{table}\n" if not table.startswith("spec") else f"[tool]\n{table}\n"
    write(".devkit/config.toml", body)
    with pytest.raises(SpecConfigError) as caught:
        read_spec_config(workspace)
    assert caught.value.code == "SPEC_CONFIG_INVALID"
    result = _policy(workspace)
    assert result.exit_code == 2 and "(SPEC_CONFIG_INVALID)" in result.stderr


@pytest.mark.contract("CAP-DLV-project-policy#defaults")
def test_absent_table_is_the_default(workspace: Path) -> None:
    assert read_spec_config(workspace) == SpecConfig()
    assert SpecConfig().worktree == "auto" and SpecConfig().depth_escalation == "auto"


@pytest.mark.contract("CAP-DLV-project-policy#strict-table")
def test_a_boolean_pull_request_policy_stops_the_command(workspace: Path, write: Write) -> None:
    write(".devkit/config.toml", "[worktree]\npull_request = true\n")
    result = _policy(workspace)
    assert result.exit_code == 2 and "WORKTREE_CONFIG_INVALID" in result.stderr


def test_spec_config_error_is_a_config_error() -> None:
    from devkit_dist.base.errors import ConfigError

    assert issubclass(SpecConfigError, ConfigError)


@pytest.mark.parametrize("policy", ["ask", "auto", "off"])
@pytest.mark.contract("CAP-DLV-project-policy#decision-boundaries-and-task-intent")
def test_retired_intent_key_warns_without_active_gate(workspace: Path, write: Write, policy: str) -> None:
    write(".devkit/config.toml", f'[workflow.approvals]\nplan-intent = "{policy}"\ncustom = "off"\n')
    result = _policy(workspace)
    assert result.exit_code == 0, result.output
    assert "GATE_POLICY: plan-intent" not in result.stdout
    assert "[GATE_POLICY: custom policy=off source=config]" in result.stdout
    data = json.loads(_policy(workspace, "--format", "json").stdout)
    assert "plan-intent" not in data["approvals"]
    assert data["notices"][0]["code"] == "SPEC_APPROVAL_KEY_IGNORED"
    assert "Remove plan-intent" in data["notices"][0]["advisory"]["fix"]
    assert _policy(workspace, "--strict").exit_code == 1


@pytest.mark.parametrize(
    "table,devkit_table",
    [
        ('[tool.spec.approvals]\ndev-integration = "auto"', '[workflow.approvals]\ndev-integration = "auto"'),
        ('[tool.spec.stages]\ncollect-feedback = "off"', '[workflow.stages]\ncollect-feedback = "off"'),
        ('[tool.spec]\npull_request = "required"', '[worktree]\npull_request = "required"'),
        ("[tool.spec]\ndelete_branch = false", "[worktree]\ndelete_branch = false"),
        ('[tool.spec]\nmerge = "ff-only"', '[worktree]\nmerge = "ff-only"'),
        ('[tool.spec]\nsetup = "uv sync"', '[worktree]\nsetup = "uv sync"'),
    ],
)
@pytest.mark.contract("CAP-DLV-project-policy#devkit-tables-first")
def test_a_policy_devkit_models_is_refused_in_tool_spec(
    workspace: Path, write: Write, table: str, devkit_table: str
) -> None:
    write(".devkit/config.toml", table + "\n")
    with pytest.raises(SpecConfigError) as caught:
        read_spec_config(workspace)
    assert caught.value.code == "SPEC_CONFIG_INVALID"
    result = _policy(workspace, "--format", "json")
    assert result.exit_code == 2 and json.loads(result.stdout)["error"]["code"] == "SPEC_CONFIG_INVALID"
    # The same policy in devkit's own table is accepted and leaves [tool.spec] at its defaults.
    write(".devkit/config.toml", devkit_table + "\n")
    assert read_spec_config(workspace) == SpecConfig()
    assert _policy(workspace).exit_code == 0


@pytest.mark.contract("CAP-DLV-project-policy#read-through-the-command")
def test_the_command_is_the_policy_read_and_its_error_carries_no_policy(workspace: Path, write: Write) -> None:
    payload = json.loads(_policy(workspace, "--format", "json").stdout)
    assert payload["approvals"]["dev-integration"]["policy"] == "ask"
    write(".devkit/config.toml", '[workflow.approvals]\ndev-integration = "off"\n')
    text = _policy(workspace)
    assert text.exit_code == 2 and text.stdout == ""
    assert "(SPEC_CONFIG_INVALID)" in text.stderr and "[ACTION] INPUT_ERROR" in text.stderr
    # A policy-dependent caller gets an error object, never a policy to act on.
    failed = json.loads(_policy(workspace, "--format", "json").stdout)
    assert set(failed) == {"error"} and failed["error"]["code"] == "SPEC_CONFIG_INVALID"
    assert failed["error"]["exit_code"] == 2


@pytest.mark.contract("CAP-DLV-project-policy#autonomy-between-boundaries")
def test_a_routine_finding_is_reported_with_a_code_and_action_without_asking(workspace: Path, write: Write) -> None:
    write(".devkit/config.toml", '[workflow.approvals]\nexception = "auto"\n')
    result = CliRunner().invoke(devkit_cli, ["spec", "policy", "-w", str(workspace)], input="")
    assert result.exit_code == 0, result.output
    assert "(SPEC_APPROVAL_KEY_IGNORED)" in result.stderr
    assert "[ACTION] CONTINUE" in result.stderr and "[FIX]" in result.stderr
    assert "[y/N]" not in result.output and "Continue?" not in result.output
