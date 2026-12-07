"""``devkit docs evidence`` with a stubbed collection run (``SPEC-contract-test-marker`` AC-10 to AC-13,
``SPEC-rule-status-lookup`` AC-02).

The collection subprocess is replaced by a recorded ``CollectionRun``; the E2E module runs the real collection.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from click.testing import CliRunner, Result
from devkit_dist.cli import cli as devkit_cli
from docs_support.contract import write_project, write_status_project

from devkit_docs.features.evidence.models.evidence import EvidenceIndex, EvidenceTest
from devkit_docs.features.evidence.repositories import collection
from devkit_docs.features.evidence.repositories.collection import CollectionRun
from devkit_docs.features.evidence.usecases import collect as collect_module

INDEX = EvidenceIndex(
    2,
    {
        "CAP-A-x#first": (
            EvidenceTest("tests/test_a.py::test_one", True, None, False),
            EvidenceTest("tests/test_a.py::test_two", False, "xfail", False),
        )
    },
)


@pytest.fixture
def project(tmp_path: Path) -> Path:
    return write_project(tmp_path / "project")


@pytest.fixture
def runs(monkeypatch: pytest.MonkeyPatch) -> list[Path]:
    """Record each collection run and answer with ``INDEX``."""
    seen: list[Path] = []

    def run(root: Path, python: str) -> CollectionRun:
        seen.append(root)
        return CollectionRun(0, "2 tests collected", json.dumps(INDEX.to_dict()))

    monkeypatch.setattr(collect_module, "run_collection", run)
    return seen


def _evidence(project: Path, *args: str) -> Result:
    return CliRunner().invoke(devkit_cli, ["docs", "evidence", *args, "-w", str(project)])


@pytest.mark.contract("CAP-DOCS-contract-evidence#missing-evidence-is-data")
def test_the_text_report_lists_each_rule_then_the_summary(project: Path, runs: list[Path]) -> None:
    result = _evidence(project)
    assert result.exit_code == 0, result.output
    assert result.stdout.splitlines() == [
        "[RULE_EVIDENCE: CAP-A-x#first counted=1 excluded=1 conditional=0 status=linked marker=- work=-]",
        "[RULE_EVIDENCE: CAP-A-x#second counted=0 excluded=0 conditional=0 status=unlinked marker=- work=-]",
        "[RULE_EVIDENCE: CAP-B-y#only counted=0 excluded=0 conditional=0 status=unlinked marker=- work=-]",
        "[EVIDENCE_AREA: alpha rules=2 linked=1 unlinked=1 planned=0 partial=0]",
        "[EVIDENCE_AREA: beta rules=1 linked=0 unlinked=1 planned=0 partial=0]",
        "[EVIDENCE_SUMMARY: rules=3 covered=1 uncovered=2 linked=1 unlinked=2 planned=0 partial=0 uncollected=0 collected=2 head=-]",
        "[PAGE: total=3 offset=0 limit=20 count=3 next=-]",
    ]
    assert runs == [project.resolve()]


def test_a_named_rule_lists_its_tests(project: Path, runs: list[Path]) -> None:
    result = _evidence(project, "CAP-A-old#first")
    assert result.exit_code == 0, result.output
    assert result.stdout.splitlines()[:3] == [
        "[RULE_EVIDENCE: CAP-A-x#first counted=1 excluded=1 conditional=0 status=linked marker=- work=-]",
        "[EVIDENCE_TEST: tests/test_a.py::test_one rule=CAP-A-x#first counted=yes reason=- conditional=no source=pytest]",
        "[EVIDENCE_TEST: tests/test_a.py::test_two rule=CAP-A-x#first counted=no reason=xfail conditional=no source=pytest]",
    ]


@pytest.mark.contract("CAP-DOCS-contract-evidence#selection")
def test_a_capability_selects_its_rules_without_test_lines(project: Path, runs: list[Path]) -> None:
    lines = _evidence(project, "CAP-A-x").stdout.splitlines()
    assert lines[:2] == [
        "[RULE_EVIDENCE: CAP-A-x#first counted=1 excluded=1 conditional=0 status=linked marker=- work=-]",
        "[RULE_EVIDENCE: CAP-A-x#second counted=0 excluded=0 conditional=0 status=unlinked marker=- work=-]",
    ]
    assert lines[2] == "[EVIDENCE_AREA: alpha rules=2 linked=1 unlinked=1 planned=0 partial=0]"
    assert lines[3].startswith("[EVIDENCE_SUMMARY: rules=2 covered=1 uncovered=1 ")


@pytest.mark.contract("CAP-DOCS-contract-evidence#selection")
def test_area_and_uncovered_narrow_the_selection(project: Path, runs: list[Path]) -> None:
    assert _evidence(project, "--area", "bet").stdout.splitlines()[0] == (
        "[RULE_EVIDENCE: CAP-B-y#only counted=0 excluded=0 conditional=0 status=unlinked marker=- work=-]"
    )
    lines = _evidence(project, "--uncovered").stdout.splitlines()
    assert [line.split()[1] for line in lines[:2]] == ["CAP-A-x#second", "CAP-B-y#only"]
    assert lines[4].startswith("[EVIDENCE_SUMMARY: rules=2 covered=0 uncovered=2 ")


def test_paging_prints_the_next_command(project: Path, runs: list[Path]) -> None:
    lines = _evidence(project, "--uncovered", "--limit", "1").stdout.splitlines()
    assert lines[0].startswith("[RULE_EVIDENCE: CAP-A-x#second ")
    assert lines[4] == "[PAGE: total=2 offset=0 limit=1 count=1 next=1]"
    assert lines[5] == f"[NEXT_CMD: uv run devkit docs evidence --uncovered -w {project} --limit 1 --offset 1]"


def test_an_empty_selection_still_prints_the_summary_and_page(project: Path, runs: list[Path]) -> None:
    assert _evidence(project, "--area", "none").stdout.splitlines() == [
        "[EVIDENCE_SUMMARY: rules=0 covered=0 uncovered=0 linked=0 unlinked=0 planned=0 partial=0 uncollected=0 collected=2 head=-]",
        "[PAGE: total=0 offset=0 limit=20 count=0 next=-]",
    ]


@pytest.mark.contract("CAP-DOCS-contract-evidence#area-without-a-match")
def test_an_unmatched_area_reports_a_notice_naming_the_areas(project: Path, runs: list[Path]) -> None:
    """``SPEC-evidence-area-notice`` AC-01."""
    result = _evidence(project, "--area", "WT")
    assert result.exit_code == 0, result.output
    assert result.stdout.splitlines() == [
        "[EVIDENCE_SUMMARY: rules=0 covered=0 uncovered=0 linked=0 unlinked=0 planned=0 partial=0 uncollected=0 collected=2 head=-]",
        "[PAGE: total=0 offset=0 limit=20 count=0 next=-]",
    ]
    assert result.stderr.count("[NOTICE] (EVIDENCE_AREA_NO_MATCH) --area WT:") == 1
    assert "[FIX]    Pass a text one of these areas contains: alpha, beta" in result.stderr


@pytest.mark.contract("CAP-DOCS-contract-evidence#area-without-a-match")
def test_the_area_notice_is_json_data_and_keeps_exit_zero_under_strict(project: Path, runs: list[Path]) -> None:
    """``SPEC-evidence-area-notice`` AC-02."""
    result = _evidence(project, "--area", "WT", "--format", "json", "--strict")
    assert result.exit_code == 0, result.output
    data = json.loads(result.stdout)
    assert data["summary"]["rules"] == 0
    assert [(notice["code"], notice["level"]) for notice in data["notices"]] == [("EVIDENCE_AREA_NO_MATCH", "NOTICE")]


@pytest.mark.contract("CAP-DOCS-contract-evidence#area-without-a-match", "CAP-DOCS-contract-evidence#selection")
def test_the_area_match_stays_a_substring_of_the_area(project: Path, runs: list[Path]) -> None:
    """``SPEC-evidence-area-notice`` AC-03: a matching text gives no notice; a capability ID prefix does not match."""
    matched = _evidence(project, "--area", "BET")
    assert matched.stdout.splitlines()[0].startswith("[RULE_EVIDENCE: CAP-B-y#only ")
    assert "EVIDENCE_AREA_NO_MATCH" not in matched.stderr
    prefix = _evidence(project, "--area", "CAP-A")
    assert prefix.stdout.splitlines()[0].startswith("[EVIDENCE_SUMMARY: rules=0 ")
    assert "EVIDENCE_AREA_NO_MATCH" in prefix.stderr


@pytest.mark.contract("CAP-DOCS-contract-evidence#area-without-a-match")
def test_the_area_notice_names_the_areas_of_the_selection(project: Path, runs: list[Path]) -> None:
    """``SPEC-evidence-area-notice`` AC-04."""
    result = _evidence(project, "CAP-A-x", "--area", "beta", "--format", "json")
    assert result.exit_code == 0, result.output
    data = json.loads(result.stdout)
    assert data["summary"]["rules"] == 0
    (notice,) = [notice for notice in data["notices"] if notice["code"] == "EVIDENCE_AREA_NO_MATCH"]
    assert notice["advisory"]["fix"] == "Pass a text one of these areas contains: alpha"


def test_the_json_report(project: Path, runs: list[Path]) -> None:
    result = _evidence(project, "--format", "json", "--limit", "2")
    assert result.exit_code == 0, result.output
    data = json.loads(result.stdout)
    assert data == {
        "head": None,
        "summary": {
            "rules": 3,
            "covered": 1,
            "uncovered": 2,
            "uncollected": 0,
            "collected": 2,
            "statuses": {"linked": 1, "unlinked": 2, "planned": 0, "partial": 0},
            "areas": [
                {"area": "alpha", "rules": 2, "statuses": {"linked": 1, "unlinked": 1, "planned": 0, "partial": 0}},
                {"area": "beta", "rules": 1, "statuses": {"linked": 0, "unlinked": 1, "planned": 0, "partial": 0}},
            ],
        },
        "rules": [
            {
                "id": "CAP-A-x#first",
                "document": "CAP-A-x",
                "status": "linked",
                "marker": None,
                "work": None,
                "tests": [
                    {
                        "node": "tests/test_a.py::test_one",
                        "counted": True,
                        "reason": None,
                        "conditional": False,
                        "source": "pytest",
                    },
                    {
                        "node": "tests/test_a.py::test_two",
                        "counted": False,
                        "reason": "xfail",
                        "conditional": False,
                        "source": "pytest",
                    },
                ],
            },
            {
                "id": "CAP-A-x#second",
                "document": "CAP-A-x",
                "status": "unlinked",
                "marker": None,
                "work": None,
                "tests": [],
            },
        ],
        "total": 3,
        "offset": 0,
        "limit": 2,
        "next": 2,
        "notices": [],
    }


@pytest.mark.parametrize(
    ("argument", "code"),
    [
        ("CAP-A-none", "DOCS_ID_UNRESOLVED"),
        ("CAP-A-x#none", "DOCS_RULE_UNRESOLVED"),
        ("CAP-A-x#a#b", "DOCS_RULE_UNRESOLVED"),
    ],
)
@pytest.mark.contract("CAP-DOCS-contract-evidence#selection")
def test_an_unresolved_id_fails_before_any_collection(
    project: Path, runs: list[Path], argument: str, code: str
) -> None:
    result = _evidence(project, argument)
    assert result.exit_code == 2
    assert code in result.stderr
    assert runs == []


def test_a_document_of_another_kind_is_an_argument_error(project: Path, runs: list[Path]) -> None:
    (project / "docs/decisions").mkdir(parents=True)
    (project / "docs/decisions/ADR-a.md").write_text("---\nid: ADR-a\nstatus: accepted\n---\n# A\n", encoding="utf-8")
    result = _evidence(project, "ADR-a")
    assert result.exit_code == 2
    assert "ARGUMENT_INVALID" in result.stderr
    assert runs == []


@pytest.mark.parametrize("option", ["--limit", "--offset"])
def test_a_negative_page_option_is_an_argument_error(project: Path, runs: list[Path], option: str) -> None:
    result = _evidence(project, option, "-1")
    assert result.exit_code == 2
    assert "ARGUMENT_INVALID" in result.stderr


@pytest.mark.parametrize(
    ("run", "code"),
    [
        (
            CollectionRun(2, "ERROR collecting tests/test_a.py\nDOCS_RULE_UNRESOLVED tests/test_a.py::test_a", None),
            "EVIDENCE_COLLECTION_FAILED",
        ),
        (CollectionRun(0, "", None), "EVIDENCE_COLLECTION_FAILED"),
        (CollectionRun(0, "", "{}"), "EVIDENCE_COLLECTION_FAILED"),
        (CollectionRun(4, "error: unrecognized arguments: --contract-index=/tmp/x", None), "EVIDENCE_PLUGIN_DISABLED"),
    ],
)
def test_a_failed_collection_exits_2_with_its_code(
    project: Path, monkeypatch: pytest.MonkeyPatch, run: CollectionRun, code: str
) -> None:
    monkeypatch.setattr(collect_module, "run_collection", lambda root, python: run)
    result = _evidence(project)
    assert result.exit_code == 2
    assert code in result.stderr
    if run.returncode == 2:
        assert "DOCS_RULE_UNRESOLVED tests/test_a.py::test_a" in result.stderr


@pytest.mark.contract("CAP-DOCS-contract-evidence#evidence-report")
def test_the_failure_output_is_bounded(project: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    output = "\n".join(f"line {number}" for number in range(100))
    monkeypatch.setattr(collect_module, "run_collection", lambda root, python: CollectionRun(1, output, None))
    result = _evidence(project, "--format", "json")
    assert result.exit_code == 2
    message = json.loads(result.stdout)["error"]["message"]
    assert "line 99" in message
    assert "line 59" not in message
    assert "60 earlier lines omitted" in message


@pytest.mark.contract("CAP-DOCS-contract-evidence#collection-unavailable")
def test_without_pytest_the_collection_is_unavailable(project: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(collect_module, "pytest_importable", lambda: False)
    result = _evidence(project)
    assert result.exit_code == 2
    assert "EVIDENCE_COLLECTION_UNAVAILABLE" in result.stderr
    assert "uv run devkit docs evidence" in result.stderr


@pytest.mark.contract("CAP-DOCS-contract-evidence#evidence-report")
def test_the_collection_command_writes_the_index_into_a_removed_temporary_directory(
    project: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    temporary = tmp_path / "temporary"
    temporary.mkdir()
    monkeypatch.setattr("tempfile.tempdir", str(temporary))
    seen: list[list[str]] = []

    def fake_run(command: list[str], **kwargs: object) -> object:
        seen.append(command)
        index = Path(command[-1].split("=", 1)[1])
        index.write_text(json.dumps(INDEX.to_dict()), encoding="utf-8")
        return type("Completed", (), {"returncode": 0, "stdout": "", "stderr": ""})()

    monkeypatch.setattr(collection.subprocess, "run", fake_run)
    outcome = collection.run_collection(project, "python3")
    assert outcome.returncode == 0
    assert outcome.index is not None
    assert seen[0][:5] == ["python3", "-m", "pytest", "--collect-only", "-q"]
    assert seen[0][5].startswith("--contract-index=")
    assert list(temporary.iterdir()) == []


STATUS_INDEX = EvidenceIndex(
    3,
    {
        "CAP-S-z#planned": (EvidenceTest("tests/test_s.py::test_planned", True, None, False),),
        "CAP-S-z#covered": (EvidenceTest("tests/test_s.py::test_covered", True, None, True),),
        "CAP-S-z#bare": (EvidenceTest("tests/test_s.py::test_bare", False, "xfail", False),),
    },
)


@pytest.mark.contract(
    "CAP-DOCS-contract-evidence#status-in-the-report",
    "CAP-DOCS-contract-evidence#computed-status",
    "CAP-DOCS-contract-evidence#status-is-data",
)
def test_each_rule_carries_its_status_and_the_summary_counts_them(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    project = write_status_project(tmp_path / "project")
    run = CollectionRun(0, "3 tests collected", json.dumps(STATUS_INDEX.to_dict()))
    monkeypatch.setattr(collect_module, "run_collection", lambda root, python: run)
    result = _evidence(project, "CAP-S-z")
    assert result.exit_code == 0, result.output
    assert result.stdout.splitlines()[:7] == [
        "[RULE_EVIDENCE: CAP-S-z#planned counted=1 excluded=0 conditional=0 status=planned marker=planned work=PROP-x]",
        "[RULE_EVIDENCE: CAP-S-z#partial counted=0 excluded=0 conditional=0 status=partial marker=partial work=-]",
        "[RULE_EVIDENCE: CAP-S-z#covered counted=1 excluded=0 conditional=1 status=linked marker=- work=-]",
        "[RULE_EVIDENCE: CAP-S-z#bare counted=0 excluded=1 conditional=0 status=unlinked marker=- work=-]",
        "[RULE_EVIDENCE: CAP-S-z#wide counted=0 excluded=0 conditional=0 status=unlinked marker=- work=-]",
        "[EVIDENCE_AREA: gamma rules=5 linked=1 unlinked=2 planned=1 partial=1]",
        "[EVIDENCE_SUMMARY: rules=5 covered=2 uncovered=3 linked=1 unlinked=2 planned=1 partial=1 uncollected=0 collected=3 head=-]",
    ]
    data = json.loads(_evidence(project, "--area", "gamma", "--limit", "0", "--format", "json").stdout)
    assert data["summary"]["statuses"] == {"linked": 1, "unlinked": 2, "planned": 1, "partial": 1}
    assert (data["summary"]["covered"], data["summary"]["uncovered"]) == (2, 3)
    assert [(rule["status"], rule["marker"], rule["work"]) for rule in data["rules"]] == [
        ("planned", "planned", "PROP-x"),
        ("partial", "partial", None),
        ("linked", None, None),
        ("unlinked", None, None),
        ("unlinked", None, None),
    ]
    uncovered = _evidence(project, "CAP-S-z", "--uncovered").stdout.splitlines()
    assert [line.split()[1] for line in uncovered[:3]] == ["CAP-S-z#partial", "CAP-S-z#bare", "CAP-S-z#wide"]
