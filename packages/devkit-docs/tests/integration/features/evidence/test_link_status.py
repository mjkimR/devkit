"""Link-presence status, status selection, the area summary and invalid marker warnings in ``devkit docs evidence`` and
``devkit docs show`` with a stubbed collection run (``SPEC-opt-in-contract-evidence`` AC-01 to AC-05 and AC-11).

Fixture capabilities: CAP-A-x (area ``alpha``) with First (one counted test), Second (no test) and Third (``[partial]``);
CAP-B-y (area ``beta``) with Only (no test) and Later (``[planned: SPEC-b]``); CAP-R-r (no area) with Review
(``[review]`` text, a skipped test), Tested (``[review]`` text, a counted test) and Odd (``[review: guidance]`` text).
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from click.testing import CliRunner, Result
from devkit_dist.cli import cli as devkit_cli
from docs_support.contract import write_file, write_project

from devkit_docs.features.evidence.models.evidence import EvidenceIndex, EvidenceTest, InvalidLink
from devkit_docs.features.evidence.repositories.collection import CollectionRun
from devkit_docs.features.evidence.usecases import collect as collect_module


def _capability(document_id: str, area: str | None, rules: str) -> str:
    area_line = f"area: {area}\n" if area else ""
    return (
        f"---\nid: {document_id}\ntitle: T\nsummary: Fixture capability.\n{area_line}status: active\n---\n\n"
        f"# [{document_id}] T\n\n## 3. Rules\n\n{rules}"
    )


CAP_A = _capability(
    "CAP-A-x",
    "alpha",
    "1. **First**: the first rule.\n2. **Second**: the second rule.\n3. **Third**: [partial] the third rule.\n",
)
CAP_B = _capability("CAP-B-y", "beta", "1. **Only**: the only rule.\n2. **Later**: [planned: SPEC-b] the later rule.\n")
CAP_R = _capability(
    "CAP-R-r",
    None,
    "1. **Review**: [review] the review rule.\n"
    "2. **Tested**: [review] the tested rule.\n"
    "3. **Odd**: [review: guidance] the odd rule.\n",
)
INVALID = (
    InvalidLink("tests/test_m.py::test_mixed", "CAP-A-x#nope", "DOCS_RULE_UNRESOLVED", "no rule nope in CAP-A-x"),
    InvalidLink("tests/test_m.py::test_number", "1", "CONTRACT_MARKER_INVALID", "contract marker: 1 is not a string"),
)
COUNTED = EvidenceTest("tests/test_a.py::test_one", True, None, False)


def _index(invalid: tuple[InvalidLink, ...] = ()) -> EvidenceIndex:
    return EvidenceIndex(
        4,
        {
            "CAP-A-x#first": (COUNTED,),
            "CAP-R-r#tested": (EvidenceTest("tests/test_r.py::test_tested", True, None, False),),
            "CAP-R-r#review": (EvidenceTest("tests/test_r.py::test_skipped", False, "skip", False),),
        },
        invalid,
    )


def _project(root: Path, *, review: bool = False) -> Path:
    write_project(root, capabilities=False)
    write_file(root, "docs/capabilities/a/CAP-A-x.md", CAP_A)
    write_file(root, "docs/capabilities/b/CAP-B-y.md", CAP_B)
    write_file(root, "specs/2026-12/20261201-b/spec.md", "---\nid: SPEC-b\nstatus: planned\n---\n# [SPEC-b] B\n")
    if review:
        write_file(root, "docs/capabilities/r/CAP-R-r.md", CAP_R)
    return root


@pytest.fixture
def project(tmp_path: Path) -> Path:
    return _project(tmp_path / "project")


def _stub(monkeypatch: pytest.MonkeyPatch, index: EvidenceIndex) -> list[Path]:
    seen: list[Path] = []

    def run(root: Path, python: str) -> CollectionRun:
        seen.append(root)
        return CollectionRun(0, "4 tests collected", json.dumps(index.to_dict()))

    monkeypatch.setattr(collect_module, "run_collection", run)
    return seen


@pytest.fixture
def runs(monkeypatch: pytest.MonkeyPatch) -> list[Path]:
    return _stub(monkeypatch, _index())


def _run(project: Path, *args: str) -> Result:
    return CliRunner().invoke(devkit_cli, ["docs", *args, "-w", str(project)])


@pytest.mark.contract(
    "CAP-DOCS-contract-evidence#computed-status",
    "CAP-DOCS-contract-evidence#status-in-the-report",
    "CAP-DOCS-contract-evidence#status-is-data",
)
def test_evidence_reports_link_presence_statuses(project: Path, runs: list[Path]) -> None:
    result = _run(project, "evidence", "-n", "0")
    assert result.exit_code == 0, result.output
    assert result.stdout.splitlines() == [
        "[RULE_EVIDENCE: CAP-A-x#first counted=1 excluded=0 conditional=0 status=linked marker=- work=-]",
        "[RULE_EVIDENCE: CAP-A-x#second counted=0 excluded=0 conditional=0 status=unlinked marker=- work=-]",
        "[RULE_EVIDENCE: CAP-A-x#third counted=0 excluded=0 conditional=0 status=partial marker=partial work=-]",
        "[RULE_EVIDENCE: CAP-B-y#only counted=0 excluded=0 conditional=0 status=unlinked marker=- work=-]",
        "[RULE_EVIDENCE: CAP-B-y#later counted=0 excluded=0 conditional=0 status=planned marker=planned work=SPEC-b]",
        "[EVIDENCE_AREA: alpha rules=3 linked=1 unlinked=1 planned=0 partial=1]",
        "[EVIDENCE_AREA: beta rules=2 linked=0 unlinked=1 planned=1 partial=0]",
        "[EVIDENCE_SUMMARY: rules=5 covered=1 uncovered=4 linked=1 unlinked=2 planned=1 partial=1 uncollected=0 collected=4 head=-]",
        "[PAGE: total=5 offset=0 limit=0 count=5 next=-]",
    ]
    data = json.loads(_run(project, "evidence", "-n", "0", "--format", "json").stdout)
    statuses = data["summary"]["statuses"]
    assert statuses == {"linked": 1, "unlinked": 2, "planned": 1, "partial": 1}
    assert sum(statuses.values()) == data["summary"]["rules"]


@pytest.mark.contract("CAP-DOCS-contract-evidence#status-selection")
def test_status_keeps_the_named_statuses_before_paging(project: Path, runs: list[Path]) -> None:
    result = _run(project, "evidence", "--status", "unlinked", "-n", "1")
    assert result.exit_code == 0, result.output
    lines = result.stdout.splitlines()
    assert lines[0].startswith("[RULE_EVIDENCE: CAP-A-x#second ")
    assert lines[1:3] == [
        "[EVIDENCE_AREA: alpha rules=1 linked=0 unlinked=1 planned=0 partial=0]",
        "[EVIDENCE_AREA: beta rules=1 linked=0 unlinked=1 planned=0 partial=0]",
    ]
    assert lines[3].startswith("[EVIDENCE_SUMMARY: rules=2 covered=0 uncovered=2 linked=0 unlinked=2 ")
    assert lines[4] == "[PAGE: total=2 offset=0 limit=1 count=1 next=1]"
    assert lines[5] == f"[NEXT_CMD: uv run devkit docs evidence --status unlinked -w {project} --limit 1 --offset 1]"
    combined = json.loads(
        _run(project, "evidence", "--status", "linked", "--status", "planned", "--format", "json").stdout
    )
    assert [rule["id"] for rule in combined["rules"]] == ["CAP-A-x#first", "CAP-B-y#later"]
    assert combined["total"] == 2


@pytest.mark.parametrize(
    ("value", "fix"),
    [
        ("implemented", "--status implemented is now --status linked"),
        ("unverified", "--status unverified is now --status unlinked"),
        ("review", "--status review is retired"),
        ("bogus", "Pass --status with one of: linked, unlinked, planned, partial"),
    ],
)
@pytest.mark.contract("CAP-DOCS-contract-evidence#status-selection")
def test_a_retired_or_unknown_status_fails_before_any_collection(
    project: Path, runs: list[Path], value: str, fix: str
) -> None:
    result = _run(project, "evidence", "--status", value)
    assert result.exit_code == 2
    assert "ARGUMENT_INVALID" in result.stderr
    assert f"--status {value}" in result.stderr
    assert fix in result.stderr
    assert runs == []


@pytest.mark.contract("CAP-DOCS-contract-evidence#area-summary")
def test_the_area_summary_counts_the_whole_selection_in_text_and_json(tmp_path: Path, runs: list[Path]) -> None:
    project = _project(tmp_path / "project", review=True)
    lines = _run(project, "evidence", "-n", "1").stdout.splitlines()
    assert lines[1:4] == [
        "[EVIDENCE_AREA: - rules=3 linked=1 unlinked=2 planned=0 partial=0]",
        "[EVIDENCE_AREA: alpha rules=3 linked=1 unlinked=1 planned=0 partial=1]",
        "[EVIDENCE_AREA: beta rules=2 linked=0 unlinked=1 planned=1 partial=0]",
    ]
    assert lines[4].startswith("[EVIDENCE_SUMMARY: rules=8 ")
    data = json.loads(_run(project, "evidence", "-n", "1", "--format", "json").stdout)
    assert data["summary"]["areas"] == [
        {"area": "", "rules": 3, "statuses": {"linked": 1, "unlinked": 2, "planned": 0, "partial": 0}},
        {"area": "alpha", "rules": 3, "statuses": {"linked": 1, "unlinked": 1, "planned": 0, "partial": 1}},
        {"area": "beta", "rules": 2, "statuses": {"linked": 0, "unlinked": 1, "planned": 1, "partial": 0}},
    ]
    empty = _run(project, "evidence", "--area", "none")
    assert not [line for line in empty.stdout.splitlines() if line.startswith("[EVIDENCE_AREA:")]
    assert json.loads(_run(project, "evidence", "--area", "none", "--format", "json").stdout)["summary"]["areas"] == []


@pytest.mark.contract("CAP-DOCS-contract-evidence#rule-text-as-written", "CAP-DOCS-contract-evidence#computed-status")
def test_show_reports_linked_and_unlinked_without_a_review_notice(project: Path, runs: list[Path]) -> None:
    result = _run(project, "show", "CAP-A-x#first", "CAP-A-x#second", "--strict")
    assert result.exit_code == 0, result.output
    statuses = [line.split()[1:3] for line in result.stdout.splitlines() if line.startswith("[RULE_STATUS:")]
    assert statuses == [["CAP-A-x#first", "status=linked"], ["CAP-A-x#second", "status=unlinked"]]
    data = json.loads(_run(project, "show", "CAP-A-x#first", "--format", "json").stdout)
    assert data["rules"][0]["status"] == "linked"
    assert not [notice for notice in data["notices"] if notice["code"] == "RULE_REVIEW_TESTED"]


@pytest.mark.contract("CAP-DOCS-contract-evidence#lookup-without-collection")
def test_without_a_collection_only_a_marker_gives_a_status(project: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(collect_module, "run_collection", lambda root, python: CollectionRun(2, "ERROR", None))
    result = _run(project, "show", "CAP-A-x#first", "CAP-A-x#third")
    assert result.exit_code == 0, result.output
    lines = [line for line in result.stdout.splitlines() if line.startswith("[RULE_STATUS:")]
    assert lines[0].startswith("[RULE_STATUS: CAP-A-x#first status=- marker=- ")
    assert lines[1].startswith("[RULE_STATUS: CAP-A-x#third status=partial marker=partial ")


@pytest.mark.contract("CAP-DOCS-contract-evidence#computed-status")
def test_a_review_bracket_is_rule_text_in_reports(tmp_path: Path, runs: list[Path]) -> None:
    project = _project(tmp_path / "project", review=True)
    result = _run(project, "evidence", "CAP-R-r", "--strict")
    assert result.exit_code == 0, result.output
    assert result.stdout.splitlines()[:3] == [
        "[RULE_EVIDENCE: CAP-R-r#review counted=0 excluded=1 conditional=0 status=unlinked marker=- work=-]",
        "[RULE_EVIDENCE: CAP-R-r#tested counted=1 excluded=0 conditional=0 status=linked marker=- work=-]",
        "[RULE_EVIDENCE: CAP-R-r#odd counted=0 excluded=0 conditional=0 status=unlinked marker=- work=-]",
    ]
    assert "RULE_REVIEW_TESTED" not in result.stderr
    shown = json.loads(_run(project, "show", "CAP-R-r#tested", "--format", "json").stdout)
    assert (shown["rules"][0]["status"], shown["rules"][0]["marker"]) == ("linked", None)


@pytest.mark.contract("CAP-DOCS-contract-evidence#invalid-marker-notice")
def test_each_invalid_index_item_is_a_warning_whatever_the_selection(
    project: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _stub(monkeypatch, _index(INVALID))
    result = _run(project, "evidence", "CAP-B-y")
    assert result.exit_code == 0, result.output
    assert result.stdout.splitlines()[0].startswith("[RULE_EVIDENCE: CAP-B-y#only ")
    assert result.stderr.count("(EVIDENCE_MARKER_INVALID)") == 2
    assert "argument CAP-A-x#nope is invalid (DOCS_RULE_UNRESOLVED)" in result.stderr
    assert "[TARGET] tests/test_m.py::test_mixed" in result.stderr
    assert result.stderr.index("test_mixed") < result.stderr.index("test_number")
    assert _run(project, "evidence", "CAP-B-y", "--strict").exit_code == 1
    data = json.loads(_run(project, "evidence", "CAP-A-x#first", "--format", "json").stdout)
    assert data["rules"][0]["status"] == "linked"
    notices = [notice for notice in data["notices"] if notice["code"] == "EVIDENCE_MARKER_INVALID"]
    assert [notice["level"] for notice in notices] == ["WARNING", "WARNING"]
    assert notices[1]["advisory"]["target_files"] == ["tests/test_m.py::test_number"]
    shown = _run(project, "show", "CAP-A-x#first", "--strict")
    assert shown.exit_code == 0, shown.output
    assert "EVIDENCE_MARKER_INVALID" not in shown.stderr
