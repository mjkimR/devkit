"""The ``review`` status in ``devkit docs evidence`` and ``devkit docs show`` with a stubbed collection run
(``SPEC-review-verified-rules`` AC-03 to AC-05).

CAP-R-r is a fixture capability: ``review`` is marked ``[review]`` without tests, ``tested`` is marked ``[review]``
and has a counted test, ``odd`` carries a malformed ``[review: guidance]``, ``plain`` has no marker or test and
``planned`` is planned.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from click.testing import CliRunner, Result
from devkit_dist.cli import cli as devkit_cli
from docs_support.contract import write_file, write_project

from devkit_docs.features.evidence.models.evidence import EvidenceIndex, EvidenceTest
from devkit_docs.features.evidence.repositories.collection import CollectionRun
from devkit_docs.features.evidence.usecases import collect as collect_module

PATH = "docs/capabilities/r/CAP-R-r.md"
CAP_R = """\
---
id: CAP-R-r
title: R
summary: Fixture capability R.
area: rho
status: active
---

# [CAP-R-r] R

## 3. Rules

1. **Review**: [review] the review rule.
2. **Tested**: [review] the tested review rule.
3. **Odd**: [review: guidance] the malformed review rule.
4. **Plain**: the plain rule.
5. **Planned**: [planned: PROP-x] the planned rule.
"""
INDEX = EvidenceIndex(
    3,
    {
        "CAP-A-x#first": (EvidenceTest("tests/test_a.py::test_one", True, None, False),),
        "CAP-R-r#tested": (EvidenceTest("tests/test_r.py::test_tested", True, None, False),),
        "CAP-R-r#review": (EvidenceTest("tests/test_r.py::test_skipped", False, "skip", False),),
    },
)
TESTED_LINE = 14


@pytest.fixture
def project(tmp_path: Path) -> Path:
    root = write_project(tmp_path / "project")
    write_file(root, PATH, CAP_R)
    write_file(root, "docs/proposals/PROP-x/proposal.md", "---\nid: PROP-x\nstatus: accepted\n---\n# [PROP-x] X\n")
    return root


@pytest.fixture
def runs(monkeypatch: pytest.MonkeyPatch) -> list[Path]:
    seen: list[Path] = []

    def run(root: Path, python: str) -> CollectionRun:
        seen.append(root)
        return CollectionRun(0, "3 tests collected", json.dumps(INDEX.to_dict()))

    monkeypatch.setattr(collect_module, "run_collection", run)
    return seen


def _run(project: Path, *args: str) -> Result:
    return CliRunner().invoke(devkit_cli, ["docs", *args, "-w", str(project)])


@pytest.mark.contract(
    "CAP-DOCS-contract-evidence#review-in-reports",
    "CAP-DOCS-contract-evidence#computed-status",
    "CAP-DOCS-contract-evidence#status-in-the-report",
)
def test_evidence_reports_the_review_marker_status_and_count(project: Path, runs: list[Path]) -> None:
    result = _run(project, "evidence", "CAP-R-r")
    assert result.exit_code == 0, result.output
    assert result.stdout.splitlines()[:6] == [
        "[RULE_EVIDENCE: CAP-R-r#review counted=0 excluded=1 conditional=0 status=review marker=review work=-]",
        "[RULE_EVIDENCE: CAP-R-r#tested counted=1 excluded=0 conditional=0 status=implemented marker=review work=-]",
        "[RULE_EVIDENCE: CAP-R-r#odd counted=0 excluded=0 conditional=0 status=review marker=review work=-]",
        "[RULE_EVIDENCE: CAP-R-r#plain counted=0 excluded=0 conditional=0 status=unverified marker=- work=-]",
        "[RULE_EVIDENCE: CAP-R-r#planned counted=0 excluded=0 conditional=0 status=planned marker=planned work=PROP-x]",
        "[EVIDENCE_SUMMARY: rules=5 covered=1 uncovered=4 implemented=1 unverified=1 planned=1 partial=0 review=2 "
        "collected=3 head=-]",
    ]
    data = json.loads(_run(project, "evidence", "CAP-R-r", "--format", "json").stdout)
    statuses = data["summary"]["statuses"]
    assert statuses == {"implemented": 1, "unverified": 1, "planned": 1, "partial": 0, "review": 2}
    assert sum(statuses.values()) == data["summary"]["rules"]
    assert [(rule["status"], rule["marker"]) for rule in data["rules"]][:3] == [
        ("review", "review"),
        ("implemented", "review"),
        ("review", "review"),
    ]


@pytest.mark.contract("CAP-DOCS-contract-evidence#tested-review-marker", "CAP-DOCS-contract-evidence#status-is-data")
def test_a_tested_review_rule_raises_one_notice_that_never_changes_the_exit(project: Path, runs: list[Path]) -> None:
    result = _run(project, "evidence", "--strict")
    assert result.exit_code == 0, result.output
    assert result.stderr.count("(RULE_REVIEW_TESTED)") == 1
    assert "[NOTICE] (RULE_REVIEW_TESTED) CAP-R-r#tested " in result.stderr
    assert f"{PATH}:{TESTED_LINE}" in result.stderr
    data = json.loads(_run(project, "evidence", "--format", "json", "--strict", "--limit", "1").stdout)
    (notice,) = [notice for notice in data["notices"] if notice["code"] == "RULE_REVIEW_TESTED"]
    assert notice["level"] == "NOTICE"
    assert notice["advisory"]["target_files"] == [f"{PATH}:{TESTED_LINE}"]
    assert "Remove the [review] marker" in notice["advisory"]["fix"]
    assert data["rules"][0]["id"] == "CAP-A-x#first"  # the notice counts the selection before paging


@pytest.mark.contract("CAP-DOCS-contract-evidence#tested-review-marker")
def test_the_notice_follows_the_filters(project: Path, runs: list[Path]) -> None:
    filtered = _run(project, "evidence", "--status", "review")
    assert "RULE_REVIEW_TESTED" not in filtered.stderr
    assert "RULE_REVIEW_TESTED" in _run(project, "evidence", "CAP-R-r#tested").stderr


@pytest.mark.contract("CAP-DOCS-contract-evidence#status-selection")
def test_status_keeps_the_named_statuses_before_paging(project: Path, runs: list[Path]) -> None:
    result = _run(project, "evidence", "--status", "review", "--status", "unverified", "--limit", "2")
    assert result.exit_code == 0, result.output
    lines = result.stdout.splitlines()
    assert [line.split()[1] for line in lines[:2]] == ["CAP-A-x#second", "CAP-B-y#only"]
    assert lines[2].startswith(
        "[EVIDENCE_SUMMARY: rules=5 covered=0 uncovered=5 implemented=0 unverified=3 planned=0 partial=0 review=2 "
    )
    assert lines[3] == "[PAGE: total=5 offset=0 limit=2 count=2 next=2]"
    assert lines[4] == (
        f"[NEXT_CMD: uv run devkit docs evidence --status review --status unverified -w {project} --limit 2 --offset 2]"
    )
    combined = _run(project, "evidence", "--area", "rho", "--uncovered", "--status", "review", "-n", "0")
    assert [line.split()[1] for line in combined.stdout.splitlines()[:2]] == ["CAP-R-r#review", "CAP-R-r#odd"]
    implemented = json.loads(_run(project, "evidence", "--status", "implemented", "--format", "json").stdout)
    assert [rule["id"] for rule in implemented["rules"]] == ["CAP-A-x#first", "CAP-R-r#tested"]
    assert implemented["total"] == 2


@pytest.mark.contract("CAP-DOCS-contract-evidence#status-selection")
def test_an_unknown_status_fails_before_any_collection(project: Path, runs: list[Path]) -> None:
    result = _run(project, "evidence", "--status", "bogus")
    assert result.exit_code == 2
    assert "ARGUMENT_INVALID" in result.stderr
    assert "--status bogus" in result.stderr
    assert runs == []


@pytest.mark.contract("CAP-DOCS-contract-evidence#review-in-reports", "CAP-DOCS-contract-evidence#tested-review-marker")
def test_show_reports_the_review_status_and_the_notice(project: Path, runs: list[Path]) -> None:
    result = _run(project, "show", "CAP-R-r#review", "CAP-R-r#tested", "--strict")
    assert result.exit_code == 0, result.output
    statuses = [line.split()[1:4] for line in result.stdout.splitlines() if line.startswith("[RULE_STATUS:")]
    assert statuses == [
        ["CAP-R-r#review", "status=review", "marker=review"],
        ["CAP-R-r#tested", "status=implemented", "marker=review"],
    ]
    assert result.stderr.count("(RULE_REVIEW_TESTED)") == 1
    data = json.loads(_run(project, "show", "CAP-R-r#review", "--format", "json").stdout)
    assert (data["rules"][0]["status"], data["rules"][0]["marker"]) == ("review", "review")


@pytest.mark.contract(
    "CAP-DOCS-contract-evidence#review-in-reports", "CAP-DOCS-contract-evidence#lookup-without-collection"
)
def test_without_a_collection_a_review_rule_shows_no_status(project: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(collect_module, "run_collection", lambda root, python: CollectionRun(2, "ERROR", None))
    result = _run(project, "show", "CAP-R-r#tested")
    assert result.exit_code == 0, result.output
    assert result.stdout.splitlines()[0].startswith("[RULE_STATUS: CAP-R-r#tested status=- marker=review ")
    assert "RULE_REVIEW_TESTED" not in result.stderr
