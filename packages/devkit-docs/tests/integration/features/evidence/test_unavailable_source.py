"""An evidence source that cannot run on this host degrades the report and the lookup
(``SPEC-external-evidence-source-scoping`` AC-05 to AC-07)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from docs_support.contract import CAP_A, write_file
from docs_support.sources import docs, record_runs, source_entry, source_project

CAP_A_PARTIAL = CAP_A + "3. **Third**: [partial] the partial rule.\n"
SETUP = 'setup = "just viewer install"'


@pytest.fixture
def runs(monkeypatch: pytest.MonkeyPatch) -> list[Path]:
    return record_runs(monkeypatch)


def _project(tmp_path: Path, *entries: str) -> Path:
    project = source_project(tmp_path, *entries)
    write_file(project, "docs/capabilities/a/CAP-A-x.md", CAP_A_PARTIAL)
    return project


def _missing(extra: str = "") -> str:
    return f'[[tool.docs.evidence.sources]]\nname = "web"\ncommand = ["no-such-runner-xyz", "run"]\n{extra}\n'


@pytest.mark.contract("CAP-DOCS-contract-evidence#unavailable-source")
def test_a_source_exiting_69_is_unavailable_and_its_index_ignored(tmp_path: Path, runs: list[Path]) -> None:
    project = _project(tmp_path, source_entry("unavailable", extra=f'capabilities = ["CAP-A-x"]\n{SETUP}'))
    result = docs(project, "evidence", "CAP-A-x#first")
    assert result.exit_code == 0, result.output
    assert "source=web" not in result.stdout
    assert "EVIDENCE_SOURCE_UNAVAILABLE" in result.stderr
    assert "source web is unavailable on this host (capabilities: CAP-A-x)" in result.stderr
    assert "exited 69:" in result.stderr
    assert "node is not on PATH" in result.stderr
    assert "[FIX]    just viewer install" in result.stderr
    assert "EVIDENCE_SOURCE_FAILED" not in result.stderr
    strict = docs(project, "evidence", "CAP-A-x#first", "--strict")
    assert strict.exit_code == 1


@pytest.mark.contract("CAP-DOCS-contract-evidence#unavailable-source")
def test_a_bare_command_not_on_path_is_unavailable_for_every_capability(tmp_path: Path, runs: list[Path]) -> None:
    project = _project(tmp_path, _missing())
    result = docs(project, "evidence", "--format", "json", "-n", "0")
    assert result.exit_code == 0, result.output
    report = json.loads(result.stdout)
    [notice] = [notice for notice in report["notices"] if notice["code"] == "EVIDENCE_SOURCE_UNAVAILABLE"]
    assert "source web is unavailable on this host (capabilities: every capability)" in notice["message"]
    assert "no-such-runner-xyz is not found on PATH" in notice["message"]
    assert notice["advisory"]["fix"].startswith("Install the toolchain of the source")
    assert {rule["id"]: rule["status"] for rule in report["rules"]} == {
        "CAP-A-x#first": "linked",
        "CAP-A-x#second": None,
        "CAP-A-x#third": "partial",
        "CAP-B-y#only": None,
    }
    assert report["summary"]["uncollected"] == 2


@pytest.mark.contract(
    "CAP-DOCS-contract-evidence#status-without-a-source",
    "CAP-DOCS-contract-evidence#uncollected-in-the-summary",
)
def test_untested_rules_of_the_scope_are_uncollected(tmp_path: Path, runs: list[Path]) -> None:
    project = _project(tmp_path, _missing('capabilities = ["CAP-A-x"]'))
    result = docs(project, "evidence", "-n", "0")
    assert result.exit_code == 0, result.output
    assert result.stdout.splitlines()[:6] == [
        "[RULE_EVIDENCE: CAP-A-x#first counted=1 excluded=0 conditional=0 status=linked marker=- work=-]",
        "[RULE_EVIDENCE: CAP-A-x#second counted=0 excluded=0 conditional=0 status=- marker=- work=-]",
        "[RULE_EVIDENCE: CAP-A-x#third counted=0 excluded=0 conditional=0 status=partial marker=partial work=-]",
        "[RULE_EVIDENCE: CAP-B-y#only counted=0 excluded=0 conditional=0 status=unlinked marker=- work=-]",
        "[EVIDENCE_AREA: alpha rules=3 linked=1 unlinked=0 planned=0 partial=1]",
        "[EVIDENCE_AREA: beta rules=1 linked=0 unlinked=1 planned=0 partial=0]",
    ]
    assert result.stdout.splitlines()[6] == (
        "[EVIDENCE_SUMMARY: rules=4 covered=1 uncovered=2 linked=1 unlinked=1 planned=0 partial=1 uncollected=1 "
        "collected=3 head=-]"
    )
    summary = json.loads(docs(project, "evidence", "--format", "json").stdout)["summary"]
    assert summary["uncollected"] == 1
    assert summary["uncovered"] == 2
    assert sum(summary["statuses"].values()) + summary["uncollected"] == summary["rules"]


@pytest.mark.contract("CAP-DOCS-contract-evidence#status-without-a-source")
@pytest.mark.parametrize(
    ("args", "kept"),
    [
        (["--uncovered"], ["CAP-A-x#third", "CAP-B-y#only"]),
        (["--status", "unlinked"], ["CAP-B-y#only"]),
        (["--status", "linked", "--status", "partial"], ["CAP-A-x#first", "CAP-A-x#third"]),
    ],
)
def test_no_selection_keeps_an_uncollected_rule(
    tmp_path: Path, runs: list[Path], args: list[str], kept: list[str]
) -> None:
    project = _project(tmp_path, _missing('capabilities = ["CAP-A-x"]'))
    report = json.loads(docs(project, "evidence", *args, "--format", "json").stdout)
    assert [rule["id"] for rule in report["rules"]] == kept


@pytest.mark.contract("CAP-DOCS-contract-evidence#uncollected-in-the-summary")
def test_without_an_unavailable_source_uncollected_is_zero(tmp_path: Path, runs: list[Path]) -> None:
    project = _project(tmp_path, source_entry("ok"))
    result = docs(project, "evidence")
    assert result.exit_code == 0, result.output
    assert " uncollected=0 " in result.stdout
    assert json.loads(docs(project, "evidence", "--format", "json").stdout)["summary"]["uncollected"] == 0


@pytest.mark.contract("CAP-DOCS-contract-evidence#lookup-with-an-unavailable-source")
def test_show_keeps_the_collected_evidence_and_warns(tmp_path: Path, runs: list[Path]) -> None:
    project = _project(
        tmp_path,
        source_entry("unavailable", extra=f'capabilities = ["CAP-A-x"]\n{SETUP}'),
        source_entry("ok", name="other"),
    )
    result = docs(project, "show", "CAP-A-x#first", "CAP-A-x#second", "--format", "json")
    assert result.exit_code == 0, result.output
    shown = json.loads(result.stdout)
    first, second = shown["rules"]
    assert [(test["node"], test["source"]) for test in first["tests"]] == [
        ("tests/test_a.py::test_one", "pytest"),
        ("web/a.test.ts::a", "other"),
        ("web/b.test.ts::b", "other"),
    ]
    assert first["status"] == "linked"
    assert (second["status"], second["counted"], second["tests"]) == (None, 0, [])
    codes = [notice["code"] for notice in shown["notices"]]
    assert codes == ["EVIDENCE_SOURCE_UNAVAILABLE"]
    assert shown["collected"] == 8
    strict = docs(project, "show", "CAP-A-x#second", "--strict")
    assert strict.exit_code == 1
    assert strict.stdout.splitlines()[0].startswith("[RULE_STATUS: CAP-A-x#second status=- ")
    assert "RULE_EVIDENCE_UNCOLLECTED" not in strict.stderr


@pytest.mark.contract("CAP-DOCS-contract-evidence#source-failure")
def test_a_broken_source_after_an_unavailable_one_still_fails(tmp_path: Path, runs: list[Path]) -> None:
    project = _project(tmp_path, _missing(), source_entry("fail", name="broken"))
    result = docs(project, "evidence")
    assert result.exit_code == 2
    assert "EVIDENCE_SOURCE_FAILED" in result.stderr
    assert "source broken: exited 3" in result.stderr
    shown = docs(project, "show", "CAP-A-x#first")
    assert shown.exit_code == 0, shown.output
    assert "RULE_EVIDENCE_UNCOLLECTED" in shown.stderr
