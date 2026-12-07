"""Every rule of a ``status: planned`` capability is ``planned`` in ``devkit docs evidence`` and ``devkit docs show``
(``SPEC-living-spec-status-unification`` AC-06), with a stubbed collection run.

CAP-P-p (planned, status written `` Planned ``) and CAP-Q-q (active) are fixture capabilities with the same rules:
``tested`` is unmarked with a counted test, ``part`` is ``[partial]``, ``review`` is ``[review]`` with a counted test
and ``plain`` is unmarked without a test.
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

RULES = """
## 3. Rules

1. **Tested**: the tested rule.
2. **Part**: [partial] the partial rule.
3. **Review**: [review] the tested review rule.
4. **Plain**: the plain rule.
"""


def _capability(document_id: str, status: str) -> str:
    title = document_id.split("-")[1]
    return (
        f"---\nid: {document_id}\ntitle: {title}\nsummary: Fixture capability {title}.\narea: a\nstatus: {status}\n"
        f"---\n\n# [{document_id}] {title}\n{RULES}"
    )


def _counted(document_id: str) -> dict[str, tuple[EvidenceTest, ...]]:
    return {
        f"{document_id}#{slug}": (EvidenceTest(f"tests/test_{slug}.py::test_it", True, None, False),)
        for slug in ("tested", "part", "review")
    }


INDEX = EvidenceIndex(6, {**_counted("CAP-P-p"), **_counted("CAP-Q-q")})


@pytest.fixture
def project(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    root = write_project(tmp_path / "project")
    write_file(root, "docs/capabilities/a/CAP-P-p.md", _capability("CAP-P-p", "' Planned '"))
    write_file(root, "docs/capabilities/a/CAP-Q-q.md", _capability("CAP-Q-q", "active"))
    monkeypatch.setattr(
        collect_module,
        "run_collection",
        lambda root, python: CollectionRun(0, "6 tests collected", json.dumps(INDEX.to_dict())),
    )
    return root


def _run(project: Path, *args: str) -> Result:
    return CliRunner().invoke(devkit_cli, ["docs", *args, "-w", str(project)])


@pytest.mark.contract("CAP-DOCS-contract-evidence#planned-capability")
def test_evidence_reports_every_rule_of_a_planned_capability_as_planned(project: Path) -> None:
    data = json.loads(_run(project, "evidence", "CAP-P-p", "CAP-Q-q", "--format", "json").stdout)
    rows = [(rule["id"], rule["status"], rule["marker"], len(rule["tests"])) for rule in data["rules"]]
    assert rows == [
        ("CAP-P-p#tested", "planned", None, 1),
        ("CAP-P-p#part", "planned", "partial", 1),
        ("CAP-P-p#review", "planned", "review", 1),
        ("CAP-P-p#plain", "planned", None, 0),
        ("CAP-Q-q#tested", "implemented", None, 1),
        ("CAP-Q-q#part", "partial", "partial", 1),
        ("CAP-Q-q#review", "implemented", "review", 1),
        ("CAP-Q-q#plain", "unverified", None, 0),
    ]
    text = _run(project, "evidence", "CAP-P-p")
    assert text.stdout.splitlines()[0] == (
        "[RULE_EVIDENCE: CAP-P-p#tested counted=1 excluded=0 conditional=0 status=planned marker=- work=-]"
    )
    # A planned capability's tested [review] rule is not implemented, so it raises no RULE_REVIEW_TESTED.
    assert "CAP-P-p#review" not in text.stderr


@pytest.mark.contract("CAP-DOCS-contract-evidence#planned-capability")
def test_show_reports_the_planned_status_with_and_without_a_collection(
    project: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    result = _run(project, "show", "CAP-P-p#tested", "CAP-P-p#part", "--format", "json")
    assert result.exit_code == 0, result.output
    rules = json.loads(result.stdout)["rules"]
    assert [(rule["status"], rule["marker"], rule["counted"]) for rule in rules] == [
        ("planned", None, 1),
        ("planned", "partial", 1),
    ]
    monkeypatch.setattr(collect_module, "run_collection", lambda root, python: CollectionRun(2, "ERROR", None))
    uncollected = _run(project, "show", "CAP-P-p#plain")
    assert uncollected.stdout.splitlines()[0].startswith("[RULE_STATUS: CAP-P-p#plain status=planned marker=- ")
