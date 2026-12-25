"""``size`` is an advisory estimate that gates nothing (``SPEC-execution-size-xl-screening``): the ``sdd-proposal``
entry, ``accept --direct`` and the composed handoff never read it, while ``needs_decompose: true`` keeps its refusals."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from click.testing import CliRunner, Result
from devkit_dist.cli import cli as devkit_cli
from spec_support.proposals import TODAY, accept, write_workflow
from spec_support.scope import git, write

import devkit_spec
from devkit_spec.base.errors import HandoffNotReadyError
from devkit_spec.features.delivery.usecases.native_handoff import prepare
from devkit_spec.features.proposals import CreateProposalUseCase

DEFINITION = (
    Path(devkit_spec.__file__).parent / "bundles" / "development" / "bundle" / "workflows" / "sdd-proposal.md"
).read_text(encoding="utf-8")
UNIT = "docs/work/proposals/PROP-wide"
SCAFFOLDED = "size: M "


def _repo(tmp_path: Path, policy: str = "ask") -> Path:
    root = (tmp_path / "repo").resolve()
    root.mkdir()
    git(root, "init", "-q", "-b", "main")
    write(root, ".devkit/config.toml", f'[workflow.approvals]\nplan-intent = "{policy}"\n')
    write_workflow(root, "sdd-proposal", DEFINITION)
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "init")
    return root


def _draft(root: Path, size: str | None, extra: str = "") -> Path:
    """A bound draft with ``size`` replaced (``None``: the line removed) and ``extra`` lines after the status."""
    proposal = root / CreateProposalUseCase().execute(root, "wide", today=TODAY).path
    lines = proposal.read_text(encoding="utf-8").splitlines(keepends=True)
    at = lines.index(next(line for line in lines if line.startswith(SCAFFOLDED)))
    lines[at : at + 1] = [f"size: {size}\n"] if size is not None else []
    text = "".join(lines)
    proposal.write_text(text.replace("status: draft ", f"{extra}status: draft ", 1), encoding="utf-8")
    return proposal


def _run(root: Path, *args: str) -> Result:
    return CliRunner().invoke(devkit_cli, [*args, "-w", str(root)])


def test_the_planning_entry_reads_only_the_anchor() -> None:
    assert "    exit: [anchor-exists]\n    artifacts: [docs/work/proposals/PROP-<slug>/proposal.md]" in DEFINITION
    assert "frontmatter(proposal.md size" not in DEFINITION


@pytest.mark.contract("CAP-DLV-proposal-planning#advisory-execution-estimate")
@pytest.mark.parametrize("policy", ["ask", "auto"])
@pytest.mark.parametrize("size", ["XL", "xl", "3", None])
def test_any_size_passes_the_planning_entry(tmp_path: Path, policy: str, size: str | None) -> None:
    root = _repo(tmp_path, policy)
    _draft(root, size)
    result = _run(root, "workflow", "next", "--unit", UNIT)
    assert result.exit_code == 0, result.output
    assert "[DONE: intent-proposal" in result.stdout
    assert "frontmatter(proposal.md size" not in result.stdout
    assert "[REQUEST: id=gate:plan-intent" not in result.stdout


@pytest.mark.contract("CAP-DLV-proposal-planning#advisory-execution-estimate")
def test_the_scaffolded_size_counts_dependent_waves_only(tmp_path: Path) -> None:
    (tmp_path / ".devkit").mkdir()
    proposal = (tmp_path / CreateProposalUseCase().execute(tmp_path, "wide", today=TODAY).path).read_text(
        encoding="utf-8"
    )
    line = next(line for line in proposal.splitlines() if line.startswith(SCAFFOLDED))
    assert line.endswith("# advisory estimate, gates nothing: S | M | L | XL (dependent waves)"), line
    assert "bundle" not in line


@pytest.mark.contract("CAP-DLV-proposal-planning#backlog-changes-only-a-draft-not-in-planning")
def test_a_planning_return_marked_for_decomposition_reaches_collect_feedback(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _draft(root, "XL", "needs_decompose: true\n")
    result = _run(root, "workflow", "next", "--unit", UNIT)
    assert result.exit_code == 0, result.output
    assert "[DONE: intent-proposal" in result.stdout
    assert "[STAGE: collect-feedback " in result.stdout


def _accept_check(root: Path) -> Result:
    return _run(root, "spec", "proposal", "accept", "wide", "--by", "user", "--direct", "--check", "--note", "x",
                "--format", "json")  # fmt: skip


@pytest.mark.contract("CAP-DLV-proposal-planning#one-writer-of-an-acceptance")
@pytest.mark.parametrize("size", ["XL", "xl", "3"])
def test_a_direct_acceptance_check_ignores_the_size(tmp_path: Path, size: str) -> None:
    root = _repo(tmp_path)
    _draft(root, size)
    result = _accept_check(root)
    assert result.exit_code == 0, result.output
    checked = json.loads(result.stdout)
    assert checked["eligible"] is True and checked["pending"] == [], checked


@pytest.mark.contract("CAP-DLV-proposal-planning#one-writer-of-an-acceptance")
def test_a_direct_acceptance_check_refuses_an_xl_draft_only_for_its_split_decision(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _draft(root, "XL", "needs_decompose: true\n")
    result = _accept_check(root)
    assert result.exit_code == 1, result.output
    checked = json.loads(result.stdout)
    assert checked["eligible"] is False
    assert checked["pending"] == ["needs_decompose: true (Backlog splits it first)"], checked


def test_the_composed_handoff_refuses_an_xl_proposal_marked_for_decomposition(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    proposal = _draft(root, "XL")
    accept(proposal, "\nneeds_decompose: true")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "accepted")
    with pytest.raises(HandoffNotReadyError) as raised:
        prepare(root, "wide")
    assert raised.value.code == "SPEC_HANDOFF_NOT_READY"
    assert "needs_decompose" in raised.value.message
