"""The computed status of a capability rule (``ADR-computed-rule-status``).

A rule's status is computed on every call from its record's ``marker`` and its collected tests, never stored:
``planned`` when the marker is ``planned`` (a malformed one included), otherwise ``partial`` when it is ``partial``,
otherwise ``implemented`` when at least one collected test counts, otherwise ``unverified``. Without a collection only
the marker decides, and a rule without one has no status: ``implemented`` and ``unverified`` are never shown without
a collection (``ADR-rule-show`` decision 2).
"""

from __future__ import annotations

from collections.abc import Sequence

from devkit_docs.features.documents import PARTIAL, PLANNED, Rule
from devkit_docs.features.evidence.models.evidence import EvidenceTest

IMPLEMENTED = "implemented"
UNVERIFIED = "unverified"
STATUSES: tuple[str, ...] = (IMPLEMENTED, UNVERIFIED, PLANNED, PARTIAL)
"""Every status, in the order the evidence summary counts them."""


def rule_status(rule: Rule, tests: Sequence[EvidenceTest] | None) -> str | None:
    """The status of ``rule`` whose collected tests are ``tests`` (``None`` when no collection ran)."""
    if rule.marker in (PLANNED, PARTIAL):
        return rule.marker
    if tests is None:
        return None
    return IMPLEMENTED if any(test.counted for test in tests) else UNVERIFIED
