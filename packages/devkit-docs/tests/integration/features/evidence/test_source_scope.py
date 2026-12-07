"""Scoped evidence sources run only for a selection holding one of their capabilities
(``SPEC-external-evidence-source-scoping`` AC-02)."""

from __future__ import annotations

from pathlib import Path

import pytest
from docs_support.sources import docs, record_runs, source_entry, source_project, source_runs


@pytest.fixture
def project(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A project with the source ``beta`` scoped to CAP-B-y and the unscoped source ``any``."""
    record_runs(monkeypatch)
    return source_project(
        tmp_path,
        source_entry("both", name="beta", extra='capabilities = ["CAP-B-y"]'),
        source_entry("listed", name="any"),
    )


@pytest.mark.contract(
    "CAP-DOCS-contract-evidence#source-run",
    "CAP-DOCS-contract-evidence#evidence-report",
)
@pytest.mark.parametrize(
    "args",
    [
        ["evidence", "CAP-A-x"],
        ["evidence", "CAP-A-x#first"],
        ["evidence", "--area", "alph"],
        ["evidence", "CAP-B-y", "--area", "alpha"],
        ["show", "CAP-A-x#first"],
    ],
)
def test_a_scoped_source_is_skipped_outside_its_capabilities(project: Path, args: list[str]) -> None:
    result = docs(project, *args)
    assert result.exit_code == 0, result.output
    assert source_runs(project) == ["any"]


@pytest.mark.contract("CAP-DOCS-contract-evidence#source-run")
@pytest.mark.parametrize(
    "args",
    [
        ["evidence"],
        ["evidence", "CAP-B-y#only"],
        ["evidence", "CAP-A-x", "CAP-B-y"],
        ["evidence", "--area", "bet"],
        ["evidence", "--area", "beta", "--uncovered"],
        ["evidence", "CAP-B-y", "--status", "planned"],
        ["show", "CAP-A-x#first", "CAP-B-y#only"],
    ],
)
def test_a_scoped_source_runs_for_a_selection_holding_its_capability(project: Path, args: list[str]) -> None:
    result = docs(project, *args)
    assert result.exit_code == 0, result.output
    assert source_runs(project) == ["beta", "any"]


@pytest.mark.contract("CAP-DOCS-contract-evidence#source-run")
def test_status_and_uncovered_never_narrow_the_routing(project: Path) -> None:
    result = docs(project, "evidence", "--uncovered", "--status", "linked")
    assert result.exit_code == 0, result.output
    assert source_runs(project) == ["beta", "any"]
    assert "[RULE_EVIDENCE:" not in result.stdout


@pytest.mark.contract("CAP-DOCS-contract-evidence#source-run")
def test_an_area_matching_nothing_runs_only_unscoped_sources(project: Path) -> None:
    result = docs(project, "evidence", "--area", "none")
    assert result.exit_code == 0, result.output
    assert "EVIDENCE_AREA_NO_MATCH" in result.stderr
    assert source_runs(project) == ["any"]
