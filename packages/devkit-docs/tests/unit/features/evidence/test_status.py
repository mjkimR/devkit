"""The computed rule status and its precedence (``SPEC-rule-status-lookup`` AC-01, ``SPEC-opt-in-contract-evidence``
AC-01 and AC-02)."""

from __future__ import annotations

import pytest

from devkit_docs.features.documents import Rule
from devkit_docs.features.evidence.models.evidence import EvidenceTest
from devkit_docs.features.evidence.services.status import RETIRED, STATUSES, rule_status

COUNTED = (EvidenceTest("t.py::a", True, None, False),)
EXCLUDED = (EvidenceTest("t.py::b", False, "skip", False), EvidenceTest("t.py::c", False, "xfail", False))
SOURCE = (EvidenceTest("web/a.test.ts::renders", True, None, False, source="web"),)


def _rule(marker: str | None = None, *, malformed: bool = False) -> Rule:
    return Rule("r", "R", 1, 1, marker=marker, work="PROP-x" if marker == "planned" else None, malformed=malformed)


@pytest.mark.parametrize(
    ("rule", "tests", "expected"),
    [
        (_rule("planned"), COUNTED, "planned"),
        (_rule("planned"), (), "planned"),
        (_rule("planned", malformed=True), COUNTED, "planned"),
        (_rule("partial"), COUNTED, "partial"),
        (_rule("partial"), (), "partial"),
        (_rule(), COUNTED, "linked"),
        (_rule(), COUNTED + EXCLUDED, "linked"),
        (_rule(), SOURCE, "linked"),
        (_rule(), EXCLUDED, "unlinked"),
        (_rule(), (), "unlinked"),
    ],
)
@pytest.mark.contract("CAP-DOCS-contract-evidence#computed-status")
def test_status_follows_the_precedence(rule: Rule, tests: tuple[EvidenceTest, ...], expected: str) -> None:
    assert rule_status(rule, tests) == expected


@pytest.mark.parametrize(("marker", "expected"), [("planned", "planned"), ("partial", "partial"), (None, None)])
@pytest.mark.contract("CAP-DOCS-contract-evidence#lookup-without-collection")
def test_without_a_collection_only_the_marker_gives_a_status(marker: str | None, expected: str | None) -> None:
    assert rule_status(_rule(marker), None) == expected


def test_the_summary_order_holds_every_status() -> None:
    assert STATUSES == ("linked", "unlinked", "planned", "partial")


@pytest.mark.contract("CAP-DOCS-contract-evidence#status-selection")
def test_each_retired_status_names_its_replacement_or_retirement() -> None:
    assert set(RETIRED) == {"implemented", "unverified", "review"}
    assert "--status linked" in RETIRED["implemented"]
    assert "--status unlinked" in RETIRED["unverified"]
    assert "retired" in RETIRED["review"]
    assert not set(RETIRED) & set(STATUSES)
