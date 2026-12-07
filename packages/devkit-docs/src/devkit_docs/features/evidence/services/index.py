"""The collected index built from the tests of a completed collection."""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from devkit_docs.features.evidence.models.evidence import EvidenceIndex, EvidenceTest, InvalidLink, MarkUse
from devkit_docs.features.evidence.services.marks import counting

CollectedTest = tuple[str, Sequence[MarkUse]]
"""A collected test's node ID and every mark that applies to it."""


def build_index(
    collected: int,
    tests: Sequence[CollectedTest],
    rules: Mapping[str, tuple[str, ...]],
    invalid: Sequence[InvalidLink] = (),
) -> EvidenceIndex:
    """The index of a collection of ``collected`` items: each of ``tests`` (in collection order) with canonical rule
    IDs in ``rules`` is listed under each of them with its counting fields; ``invalid`` is carried as given."""
    listed: dict[str, list[EvidenceTest]] = {}
    for node, marks in tests:
        named = rules.get(node, ())
        if not named:
            continue
        counted, reason, conditional = counting(marks)
        for rule in named:
            listed.setdefault(rule, []).append(EvidenceTest(node, counted, reason, conditional))
    return EvidenceIndex(collected, {rule: tuple(found) for rule, found in listed.items()}, tuple(invalid))
