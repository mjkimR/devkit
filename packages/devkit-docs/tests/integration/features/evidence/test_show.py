"""``devkit docs show`` with a stubbed collection run (``SPEC-rule-status-lookup`` AC-03 to AC-07).

The collection subprocess is replaced by a recorded ``CollectionRun``; the E2E module runs the real collection.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from click.testing import CliRunner, Result
from devkit_dist.cli import cli as devkit_cli
from docs_support.contract import CAP_S, write_status_project

from devkit_docs.features.evidence.models.evidence import EvidenceIndex, EvidenceTest
from devkit_docs.features.evidence.repositories.collection import CollectionRun
from devkit_docs.features.evidence.usecases import collect as collect_module

PATH = "docs/capabilities/s/CAP-S-z.md"
INDEX = EvidenceIndex(
    4,
    {
        "CAP-S-z#planned": (
            EvidenceTest("tests/test_s.py::test_one", True, None, False),
            EvidenceTest("tests/test_s.py::test_two", False, "skip", False),
        ),
        "CAP-S-z#covered": (EvidenceTest("tests/test_s.py::test_three", True, None, True),),
    },
)


@pytest.fixture
def project(tmp_path: Path) -> Path:
    return write_status_project(tmp_path / "project")


@pytest.fixture
def runs(monkeypatch: pytest.MonkeyPatch) -> list[Path]:
    """Record each collection run and answer with ``INDEX``."""
    seen: list[Path] = []

    def run(root: Path, python: str) -> CollectionRun:
        seen.append(root)
        return CollectionRun(0, "4 tests collected", json.dumps(INDEX.to_dict()))

    monkeypatch.setattr(collect_module, "run_collection", run)
    return seen


def _show(project: Path, *args: str) -> Result:
    return CliRunner().invoke(devkit_cli, ["docs", "show", *args, "-w", str(project)])


def _rule_lines(number: int) -> list[str]:
    """The lines of rule ``number`` of the fixture as written."""
    body = CAP_S.splitlines()
    start = next(index for index, line in enumerate(body) if line.startswith(f"{number}. **"))
    end = next((index for index, line in enumerate(body) if line.startswith(f"{number + 1}. **")), len(body))
    return body[start:end]


@pytest.mark.contract(
    "CAP-DOCS-contract-evidence#decisions-cited-in-the-rule",
    "CAP-DOCS-contract-evidence#rule-entrypoints",
    "CAP-DOCS-contract-evidence#rule-tests",
    "CAP-DOCS-contract-evidence#rule-text-as-written",
    "CAP-DOCS-contract-evidence#lookup-is-data",
)
def test_the_text_lookup_prints_results_then_summary_then_text(project: Path, runs: list[Path]) -> None:
    result = _show(project, "CAP-S-z#planned")
    assert result.exit_code == 0, result.output
    text = _rule_lines(1)
    assert result.stdout.splitlines() == [
        "[RULE_STATUS: CAP-S-z#planned status=planned marker=planned counted=1 "
        f"excluded=1 conditional=0 document=CAP-S-z document_status=active path={PATH} line=17 name=Planned]",
        "[RULE_DECISION: CAP-S-z#planned decision=ADR-a status=accepted path=docs/decisions/ADR-a.md]",
        "[RULE_DECISION: CAP-S-z#planned decision=PADR-b status=accepted "
        "path=docs/proposals/PROP-x/decisions/PADR-b.md]",
        "[RULE_DECISION: CAP-S-z#planned decision=ADR-c status=superseded path=docs/decisions/ADR-c.md]",
        "[RULE_ENTRYPOINT: CAP-S-z#planned path=src/z.py source=rule]",
        "[RULE_ENTRYPOINT: CAP-S-z#planned path=src/z.py source=document]",
        "[EVIDENCE_TEST: tests/test_s.py::test_one rule=CAP-S-z#planned counted=yes reason=- conditional=no source=pytest]",
        "[EVIDENCE_TEST: tests/test_s.py::test_two rule=CAP-S-z#planned counted=no reason=skip conditional=no source=pytest]",
        "[RULE_SHOW: rules=1 documents=0 collected=4 head=-]",
        f"[RULE_TEXT: CAP-S-z#planned lines={len(text)}]",
        *text,
    ]
    # The planned rule has a counted test: one RULE_PLANNED_LINKED notice, the exit unchanged.
    assert "(RULE_PLANNED_LINKED) CAP-S-z#planned" in result.stderr
    assert runs == [project.resolve()]


@pytest.mark.contract(
    "CAP-DOCS-contract-evidence#rule-arguments-only",
    "CAP-DOCS-contract-evidence#one-collection-per-call",
    "CAP-DOCS-contract-evidence#no-stored-status",
)
def test_the_json_lookup_keeps_first_argument_order_and_collects_once(project: Path, runs: list[Path]) -> None:
    result = _show(project, "CAP-S-old#covered", "CAP-S-z#covered", "CAP-S-z#bare", "--format", "json")
    assert result.exit_code == 0, result.output
    data = json.loads(result.stdout)
    assert list(data) == ["head", "collected", "rules", "documents", "active_work", "notices"]
    assert (data["head"], data["collected"], data["notices"]) == (None, 4, [])
    covered, bare = data["rules"]
    assert covered == {
        "id": "CAP-S-z#covered",
        "document": "CAP-S-z",
        "slug": "covered",
        "name": "Covered",
        "path": PATH,
        "line": 20,
        "document_status": "active",
        "alias": "CAP-S-old",
        "status": "linked",
        "marker": None,
        "counted": 1,
        "excluded": 0,
        "conditional": 1,
        "decisions": [],
        "entrypoints": [{"path": "src/z.py", "source": "document"}],
        "tests": [
            {
                "node": "tests/test_s.py::test_three",
                "counted": True,
                "reason": None,
                "conditional": True,
                "source": "pytest",
            }
        ],
        "text": "3. **Covered**: the covered rule.",
    }
    assert (bare["id"], bare["alias"], bare["status"], bare["tests"]) == ("CAP-S-z#bare", None, "unlinked", [])
    assert runs == [project.resolve()]


@pytest.mark.contract("CAP-DOCS-contract-evidence#rule-arguments-only")
def test_every_argument_error_is_reported_before_any_collection(project: Path, runs: list[Path]) -> None:
    result = _show(project, "CAP-S-none#first", "CAP-S-z#none", "PROP-x", "CAP-S-z", "ADR-a", "CAP-S-z#planned")
    assert result.exit_code == 2
    assert "RULE_STATUS" not in result.stdout and "DOCUMENT_SHOW" not in result.stdout
    codes = [line.split("(")[1].split(")")[0] for line in result.stderr.splitlines() if line.startswith("[ERROR]")]
    assert codes == ["DOCS_ID_UNRESOLVED", "DOCS_RULE_UNRESOLVED", "ARGUMENT_INVALID"]
    assert "PROP-x is a proposal document" in result.stderr
    assert runs == []
    data = json.loads(_show(project, "PROP-x", "--format", "json").stdout)
    assert [error["code"] for error in data["errors"]] == ["ARGUMENT_INVALID"]
    assert runs == []


@pytest.mark.parametrize(
    ("run", "code"),
    [
        (CollectionRun(2, "ERROR collecting tests/test_s.py", None), "EVIDENCE_COLLECTION_FAILED"),
        (CollectionRun(4, "error: unrecognized arguments: --contract-index=/tmp/x", None), "EVIDENCE_PLUGIN_DISABLED"),
        (None, "EVIDENCE_COLLECTION_UNAVAILABLE"),
    ],
)
@pytest.mark.contract("CAP-DOCS-contract-evidence#lookup-without-collection")
def test_a_failed_collection_degrades_to_marker_status(
    project: Path, monkeypatch: pytest.MonkeyPatch, run: CollectionRun | None, code: str
) -> None:
    if run is None:
        monkeypatch.setattr(collect_module, "pytest_importable", lambda: False)
    else:
        monkeypatch.setattr(collect_module, "run_collection", lambda root, python: run)
    rules = ("CAP-S-z#planned", "CAP-S-z#partial", "CAP-S-z#covered")
    result = _show(project, *rules)
    assert result.exit_code == 0, result.output
    lines = result.stdout.splitlines()
    statuses = [line.split()[2] for line in lines if line.startswith("[RULE_STATUS:")]
    assert statuses == ["status=planned", "status=partial", "status=-"]
    assert all("counted=- excluded=- conditional=-" in line for line in lines if line.startswith("[RULE_STATUS:"))
    assert not any(line.startswith("[EVIDENCE_TEST:") for line in lines)
    assert "[RULE_SHOW: rules=3 documents=0 collected=- head=-]" in lines
    assert "(RULE_EVIDENCE_UNCOLLECTED)" in result.stderr
    assert code in result.stderr
    strict = CliRunner().invoke(devkit_cli, ["docs", "show", *rules, "-w", str(project), "--strict"])
    assert strict.exit_code == 1
    data = json.loads(_show(project, *rules, "--format", "json").stdout)
    assert data["collected"] is None
    assert [rule["status"] for rule in data["rules"]] == ["planned", "partial", None]
    assert {rule["counted"] for rule in data["rules"]} == {None}
    assert [notice["code"] for notice in data["notices"]] == ["RULE_EVIDENCE_UNCOLLECTED"]


@pytest.mark.contract("CAP-DOCS-contract-evidence#lookup-without-collection")
def test_the_uncollected_warning_carries_the_cause_fix(project: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(collect_module, "pytest_importable", lambda: False)
    notice = json.loads(_show(project, "CAP-S-z#bare", "--format", "json").stdout)["notices"][0]
    assert "EVIDENCE_COLLECTION_UNAVAILABLE" in notice["message"]
    assert "uv run devkit docs evidence" in json.dumps(notice)


@pytest.mark.contract("CAP-DOCS-contract-evidence#rule-entrypoints")
def test_invalid_rule_entrypoints_are_warnings(project: Path, runs: list[Path]) -> None:
    result = _show(project, "CAP-S-z#wide")
    assert result.exit_code == 0, result.output
    entrypoints = [line for line in result.stdout.splitlines() if line.startswith("[RULE_ENTRYPOINT:")]
    assert entrypoints == [
        "[RULE_ENTRYPOINT: CAP-S-z#wide path=src/z.py source=rule]",
        "[RULE_ENTRYPOINT: CAP-S-z#wide path=src/z.py source=document]",
    ]
    assert result.stderr.count("(RULE_ENTRYPOINT_INVALID)") == 4
    assert "src/fenced.py" not in result.stderr
    assert f"{PATH}:23" in result.stderr
    assert _show(project, "CAP-S-z#wide", "--strict").exit_code == 1
