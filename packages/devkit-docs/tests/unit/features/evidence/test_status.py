"""The computed rule status and its precedence (``SPEC-rule-status-lookup`` AC-01, ``SPEC-review-verified-rules``
AC-02)."""

from __future__ import annotations

import pytest

from devkit_docs.features.documents import Rule
from devkit_docs.features.evidence.models.evidence import EvidenceTest
from devkit_docs.features.evidence.services.status import STATUSES, review_tested, rule_status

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
        (_rule("review"), COUNTED, "implemented"),
        (_rule("review"), EXCLUDED, "review"),
        (_rule("review"), (), "review"),
        (_rule("review", malformed=True), (), "review"),
        (_rule("review", malformed=True), COUNTED, "implemented"),
    ],
)
@pytest.mark.contract("CAP-DOCS-contract-evidence#computed-status")
def test_status_follows_the_precedence(rule: Rule, tests: tuple[EvidenceTest, ...], expected: str) -> None:
    assert rule_status(rule, tests) == expected


@pytest.mark.parametrize(
    ("marker", "expected"), [("planned", "planned"), ("partial", "partial"), ("review", None), (None, None)]
)
@pytest.mark.contract("CAP-DOCS-contract-evidence#lookup-without-collection")
def test_without_a_collection_only_the_marker_gives_a_status(marker: str | None, expected: str | None) -> None:
    assert rule_status(_rule(marker), None) == expected


def test_the_summary_order_holds_every_status() -> None:
    assert STATUSES == ("implemented", "unverified", "planned", "partial", "review")


@pytest.mark.contract("CAP-DOCS-contract-evidence#tested-review-marker")
def test_only_a_tested_review_rule_yields_the_notice() -> None:
    notice = review_tested("CAP-A-x#r", _rule("review"), COUNTED, "docs/a.md")
    assert notice is not None
    assert (notice.code, notice.target_files, notice.level.name) == ("RULE_REVIEW_TESTED", ("docs/a.md:1",), "NOTICE")
    assert notice.message.startswith("CAP-A-x#r ")
    assert review_tested("CAP-A-x#r", _rule("review"), (), "docs/a.md") is None
    assert review_tested("CAP-A-x#r", _rule("review"), None, "docs/a.md") is None
    assert review_tested("CAP-A-x#r", _rule(), COUNTED, "docs/a.md") is None
    assert review_tested("CAP-A-x#r", _rule("partial"), COUNTED, "docs/a.md") is None
