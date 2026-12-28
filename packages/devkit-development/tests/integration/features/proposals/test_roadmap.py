"""Proposal creation is independent of milestones and handoff preserves origins."""

import inspect
import subprocess
from pathlib import Path

import pytest
from click.testing import CliRunner
from devkit_core.core import ArgumentError
from devkit_core.core.frontmatter import parse
from devkit_dist.cli import cli
from spec_support.proposals import TODAY, accept

from devkit_spec.base.errors import ProposalInPlanningError
from devkit_spec.features.proposals import CreateProposalUseCase, create_spec, handoff_proposal


@pytest.mark.parametrize("flag", ["--milestone", "-m"])
def test_proposal_creation_rejects_milestone_options(workspace: Path, flag: str) -> None:
    result = CliRunner().invoke(cli, ["spec", "proposal", "new", "child", flag, "MS-foundation", "-w", str(workspace)])
    assert result.exit_code == 2
    assert f"No such option '{flag}'" in result.output
    assert "milestone" not in inspect.signature(CreateProposalUseCase.execute).parameters
    assert "milestone" not in inspect.signature(create_spec).parameters
    assert not (workspace / "docs/work/proposals/PROP-child").exists()
    assert not (workspace / "specs").exists()


@pytest.mark.contract("CAP-DLV-spec-bundles#optional-fields")
def test_cli_and_handoff_preserve_provenance(workspace: Path) -> None:
    CreateProposalUseCase().execute(workspace, "parent")
    runner = CliRunner()
    result = runner.invoke(
        cli,
        [
            "spec",
            "proposal",
            "new",
            "child",
            "--decomposed-from",
            "PROP-parent",
            "-w",
            str(workspace),
        ],
    )
    assert result.exit_code == 0, result.output
    anchor = workspace / "docs/work/proposals/PROP-child/proposal.md"
    accept(anchor, "\nsupersedes: PROP-retired")
    handed = handoff_proposal(workspace, "child", today=TODAY)
    data = parse((workspace / handed.dir / "spec.md").read_text()).data
    assert data is not None
    assert {key: data[key] for key in ("decomposed_from", "supersedes")} == {
        "decomposed_from": "PROP-parent",
        "supersedes": "PROP-retired",
    }
    assert "milestone" not in data
    created = runner.invoke(cli, ["spec", "new", "independent", "--milestone", "MS-foundation", "-w", str(workspace)])
    assert created.exit_code == 2
    assert "No such option '--milestone'" in created.output


@pytest.mark.parametrize("value", ["PROP-parent", " PROP-parent:", "PROP-Parent", "PROP-parent.md"])
def test_decomposition_records_the_normalized_parent_id(workspace: Path, value: str) -> None:
    CreateProposalUseCase().execute(workspace, "parent")
    created = CreateProposalUseCase().execute(workspace, "child", decomposed_from=value)
    data = parse((workspace / created.path).read_text()).data
    assert data is not None and data["decomposed_from"] == "PROP-parent"


@pytest.mark.parametrize("value", ["PROP-child:", "PROP-Child"])
def test_decomposition_rejects_the_proposal_itself_in_any_spelling(workspace: Path, value: str) -> None:
    with pytest.raises(ArgumentError):
        CreateProposalUseCase().execute(workspace, "child", decomposed_from=value)


def test_decomposition_rejects_noneditable_parent(workspace: Path) -> None:
    parent = workspace / CreateProposalUseCase().execute(workspace, "parent").path
    accept(parent)
    with pytest.raises(ProposalInPlanningError):
        CreateProposalUseCase().execute(workspace, "child", decomposed_from="PROP-parent")
    assert not (workspace / "docs/work/proposals/PROP-child").exists()


def test_decomposition_allows_planning_branch(workspace: Path) -> None:
    CreateProposalUseCase().execute(workspace, "parent")
    subprocess.run(["git", "init", "-q", str(workspace)], check=True)
    subprocess.run(
        [
            "git",
            "-C",
            str(workspace),
            "-c",
            "user.name=Test",
            "-c",
            "user.email=test@example.com",
            "commit",
            "--allow-empty",
            "-qm",
            "init",
        ],
        check=True,
    )
    subprocess.run(["git", "-C", str(workspace), "branch", "plan-parent"], check=True)
    assert CreateProposalUseCase().execute(workspace, "child", decomposed_from="PROP-parent").id == "PROP-child"
