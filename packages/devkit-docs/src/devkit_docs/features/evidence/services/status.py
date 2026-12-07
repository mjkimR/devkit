"""The computed status of a capability rule (``ADR-computed-rule-status``, ``ADR-review-rule-status``).

A rule's status is computed on every call from its record's ``marker`` and its collected tests, never stored:
``planned`` when the marker is ``planned`` (a malformed one included), otherwise ``partial`` when it is ``partial``,
otherwise ``implemented`` when at least one collected test counts, otherwise ``review`` when the marker is ``review`` (a
malformed one included), otherwise ``unverified``. Every rule of a capability whose own status is ``planned`` (trimmed,
any case) is ``planned`` before its marker and tests are read (``ADR-living-spec-lifecycle-status``). Without a collection only ``planned`` and ``partial`` decide, and
any other rule has no status: ``implemented``, ``review`` and ``unverified`` are never shown without a collection
(``ADR-rule-show`` decision 2), because a counted test would outrank ``review``. A ``review``-marked rule computed
``implemented`` yields the notice ``RULE_REVIEW_TESTED``.
"""

from __future__ import annotations

from collections.abc import Sequence

from devkit_docs.features.documents import PARTIAL, PLANNED, REVIEW, Document, Rule, living_status
from devkit_docs.features.evidence.models.errors import RuleReviewTestedNotice
from devkit_docs.features.evidence.models.evidence import EvidenceTest

IMPLEMENTED = "implemented"
UNVERIFIED = "unverified"
STATUSES: tuple[str, ...] = (IMPLEMENTED, UNVERIFIED, PLANNED, PARTIAL, REVIEW)
"""Every status, in the order the evidence summary counts them."""


def planned_document(document: Document) -> bool:
    """Whether the capability ``document`` is ``status: planned``, so that every rule of it is planned."""
    return living_status(document.frontmatter.get("status")) == PLANNED


def rule_status(rule: Rule, tests: Sequence[EvidenceTest] | None, *, planned: bool = False) -> str | None:
    """The status of ``rule`` whose collected tests are ``tests`` (``None`` when no collection ran); ``planned`` when
    its capability is ``status: planned``."""
    if planned:
        return PLANNED
    if rule.marker in (PLANNED, PARTIAL):
        return rule.marker
    if tests is None:
        return None
    if any(test.counted for test in tests):
        return IMPLEMENTED
    return REVIEW if rule.marker == REVIEW else UNVERIFIED


def review_tested(
    rule_id: str, rule: Rule, tests: Sequence[EvidenceTest] | None, path: str, *, planned: bool = False
) -> RuleReviewTestedNotice | None:
    """``RULE_REVIEW_TESTED`` for ``rule`` (``rule_id``, in the document at ``path``) when its marker is ``review`` and
    a counted test makes it ``implemented``; ``None`` otherwise."""
    if rule.marker != REVIEW or rule_status(rule, tests, planned=planned) != IMPLEMENTED:
        return None
    return RuleReviewTestedNotice(
        f"{rule_id} is marked [review] and a counted test verifies it; its status is implemented",
        target_files=[f"{path}:{rule.line}"],
    )
