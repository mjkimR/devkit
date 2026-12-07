"""The computed status of a capability rule (``ADR-computed-rule-status``, ``ADR-opt-in-contract-links``).

A rule's status is computed on every call from its record's ``marker`` and its collected tests, never stored:
``planned`` when the marker is ``planned`` (a malformed one included), otherwise ``partial`` when it is ``partial``,
otherwise ``linked`` when at least one collected test counts, otherwise ``unlinked``. Every rule of a capability whose
own status is ``planned`` (trimmed, any case) is ``planned`` before its marker and tests are read
(``ADR-living-spec-lifecycle-status``). ``linked`` records only that a counted test names the rule, never that the test
ran or verifies all of it. Without a collection only ``planned`` and ``partial`` decide, and any other rule has no
status: ``linked`` and ``unlinked`` are never shown without a collection of every source (``ADR-rule-show`` decision 2).
While a source whose scope holds the rule's capability is unavailable, a rule that would be ``unlinked`` (no counted
test, no ``planned`` or ``partial`` marker) has no status either: it is uncollected (``ADR-unavailable-evidence-source``).
"""

from __future__ import annotations

from collections.abc import Sequence

from devkit.advisory import AdvisoryError

from devkit_docs.features.documents import PARTIAL, PLANNED, Document, Rule, living_status
from devkit_docs.features.evidence.models.errors import RulePlannedLinkedNotice
from devkit_docs.features.evidence.models.evidence import EvidenceTest

LINKED = "linked"
UNLINKED = "unlinked"
STATUSES: tuple[str, ...] = (LINKED, UNLINKED, PLANNED, PARTIAL)
"""Every status, in the order the evidence summary counts them."""
RETIRED: dict[str, str] = {
    "implemented": f"--status implemented is now --status {LINKED}",
    "unverified": f"--status unverified is now --status {UNLINKED}",
    "review": "--status review is retired with the [review] marker; such rules are now unlinked",
}
"""The status values earlier releases accepted, each with the ``[FIX]`` that names its replacement or retirement."""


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
    return LINKED if any(test.counted for test in tests) else UNLINKED


def scoped_status(
    rule: Rule, tests: Sequence[EvidenceTest] | None, *, planned: bool = False, uncollected: bool = False
) -> str | None:
    """The status of ``rule`` as ``rule_status`` computes it, except none when ``uncollected`` (an unavailable source's
    scope holds its capability) and that status would be ``unlinked``."""
    status = rule_status(rule, tests, planned=planned)
    return None if uncollected and status == UNLINKED else status


def planned_linked(rule_id: str, rule: Rule, tests: Sequence[EvidenceTest] | None, path: str) -> AdvisoryError | None:
    """``RULE_PLANNED_LINKED`` when ``rule`` (``rule_id``, in the document at ``path``) is marked ``planned``, a
    malformed marker included, and at least one of its collected ``tests`` counts; ``None`` otherwise or without a
    collection (``ADR-bare-planned-markers``)."""
    counted = sum(test.counted for test in tests or ())
    if rule.marker != PLANNED or not counted:
        return None
    noun = "test" if counted == 1 else "tests"
    return RulePlannedLinkedNotice(
        f"{rule_id} is marked planned but has {counted} counted {noun}", target_files=[f"{path}:{rule.line}"]
    )
