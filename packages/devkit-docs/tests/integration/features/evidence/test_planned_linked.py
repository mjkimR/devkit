"""``RULE_PLANNED_LINKED`` and lookups without work (``SPEC-decouple-planned-rule-markers`` AC-04, AC-05).

The collection subprocess is replaced by a recorded ``CollectionRun``.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
from click.testing import CliRunner, Result
from devkit_dist.cli import cli as devkit_cli
from docs_support.contract import write_file, write_project

from devkit_docs.features.evidence.models.evidence import EvidenceIndex, EvidenceTest
from devkit_docs.features.evidence.repositories.collection import CollectionRun
from devkit_docs.features.evidence.usecases import collect as collect_module

PATH = "docs/capabilities/p/CAP-P-p.md"
CAP_P = """\
---
id: CAP-P-p
title: P
summary: Fixture capability P.
area: pi
status: active
---

# [CAP-P-p] P

## 3. Rules

1. **Bare tested**: [planned] a bare planned rule with a test.
2. **Legacy tested**: [planned: SPEC-gone] a legacy planned rule with a test.
3. **Untested**: [planned] a planned rule without tests.
4. **Skipped**: [planned] a planned rule whose only test is skipped.
"""
INDEX = EvidenceIndex(
    3,
    {
        "CAP-P-p#bare-tested": (EvidenceTest("tests/test_p.py::test_bare", True, None, False),),
        "CAP-P-p#legacy-tested": (EvidenceTest("tests/test_p.py::test_legacy", True, None, False),),
        "CAP-P-p#skipped": (EvidenceTest("tests/test_p.py::test_skip", False, "skip", False),),
    },
)


@pytest.fixture
def project(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    root = write_project(tmp_path / "project", capabilities=False)
    write_file(root, PATH, CAP_P)
    monkeypatch.setattr(
        collect_module, "run_collection", lambda root, python: CollectionRun(0, "3", json.dumps(INDEX.to_dict()))
    )
    return root


def _run(project: Path, *args: str) -> Result:
    return CliRunner().invoke(devkit_cli, ["docs", *args, "-w", str(project)])


def _linked(notices: list[dict[str, Any]]) -> list[tuple[Any, Any]]:
    return [(n["advisory"]["target_files"], n["level"]) for n in notices if n["code"] == "RULE_PLANNED_LINKED"]


@pytest.mark.contract(
    "CAP-DOCS-contract-evidence#planned-rule-with-a-counted-test", "CAP-DOCS-contract-evidence#status-in-the-report"
)
@pytest.mark.parametrize("strict", [False, True])
def test_evidence_returns_one_notice_per_tested_planned_rule_before_paging(project: Path, strict: bool) -> None:
    args = ["evidence", "CAP-P-p", "--limit", "1", "--offset", "3", "--format", "json"]
    result = _run(project, *args, *(["--strict"] if strict else []))
    assert result.exit_code == 0, result.output
    data = json.loads(result.stdout)
    assert [rule["id"] for rule in data["rules"]] == ["CAP-P-p#skipped"]
    assert _linked(data["notices"]) == [([f"{PATH}:13"], "NOTICE"), ([f"{PATH}:14"], "NOTICE")]
    assert data["summary"]["statuses"]["planned"] == 4
    assert all("work" not in rule for rule in data["rules"])


@pytest.mark.contract("CAP-DOCS-contract-evidence#planned-rule-with-a-counted-test")
def test_a_status_filter_that_drops_the_rule_drops_its_notice(project: Path) -> None:
    result = _run(project, "evidence", "CAP-P-p", "--status", "linked", "--format", "json")
    assert result.exit_code == 0, result.output
    assert _linked(json.loads(result.stdout)["notices"]) == []


@pytest.mark.contract("CAP-DOCS-contract-evidence#status-in-the-report")
def test_the_evidence_text_line_has_no_work(project: Path) -> None:
    result = _run(project, "evidence", "CAP-P-p#legacy-tested")
    assert result.exit_code == 0, result.output
    assert result.stdout.splitlines()[0] == (
        "[RULE_EVIDENCE: CAP-P-p#legacy-tested counted=1 excluded=0 conditional=0 status=planned marker=planned]"
    )
    assert "(RULE_PLANNED_LINKED) CAP-P-p#legacy-tested" in result.stderr


@pytest.mark.contract(
    "CAP-DOCS-contract-evidence#planned-rule-with-a-counted-test", "CAP-DOCS-contract-evidence#rule-text-as-written"
)
@pytest.mark.parametrize("strict", [False, True])
def test_show_returns_the_notice_and_no_work(project: Path, strict: bool) -> None:
    ids = ["CAP-P-p#bare-tested", "CAP-P-p#untested", "CAP-P-p#legacy-tested"]
    result = _run(project, "show", *ids, "--format", "json", *(["--strict"] if strict else []))
    assert result.exit_code == 0, result.output
    data = json.loads(result.stdout)
    assert _linked(data["notices"]) == [([f"{PATH}:13"], "NOTICE"), ([f"{PATH}:14"], "NOTICE")]
    assert [rule["status"] for rule in data["rules"]] == ["planned", "planned", "planned"]
    assert all("work" not in rule and "work_status" not in rule for rule in data["rules"])
    text = _run(project, "show", "CAP-P-p#legacy-tested")
    assert text.exit_code == 0, text.output
    status = next(line for line in text.stdout.splitlines() if line.startswith("[RULE_STATUS:"))
    assert " work=" not in status and "work_status=" not in status
