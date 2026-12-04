"""The computed rule status and its precedence (``SPEC-rule-status-lookup`` AC-01)."""

from __future__ import annotations

import pytest

from devkit_docs.features.documents import Rule
from devkit_docs.features.evidence.models.evidence import EvidenceTest
from devkit_docs.features.evidence.services.status import STATUSES, rule_status

COUNTED = (EvidenceTest("t.py::a", True, None, False),)
EXCLUDED = (EvidenceTest("t.py::b", False, "skip", False), EvidenceTest("t.py::c", False, "xfail", False))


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
        (_rule(), COUNTED, "implemented"),
        (_rule(), COUNTED + EXCLUDED, "implemented"),
        (_rule(), EXCLUDED, "unverified"),
        (_rule(), (), "unverified"),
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
    assert STATUSES == ("implemented", "unverified", "planned", "partial")
