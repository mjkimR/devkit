"""The records of contract evidence: a collected test's marks, its evidence entry and the collected index.

The index is the JSON object ``--contract-index PATH`` writes after a ``--collect-only`` run
(``CAP-DOCS-contract-evidence``)::

    {"version": 1, "collected": <items collected>,
     "rules": {"<CAP ID>#<slug>": [{"node": ..., "counted": true, "reason": null, "conditional": false}, ...]}}

Rule IDs are canonical (a marker written with a document alias is listed under the current document ID); each rule's
tests keep collection order. Nothing stores the index: it exists only as the file the option names. An evidence
source writes the same object with its rule IDs as its tests write them (``CAP-DOCS-contract-evidence`` section 3.7).
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

INDEX_VERSION = 1
SKIP = "skip"
XFAIL = "xfail"
REASONS = (SKIP, XFAIL)


@dataclass(frozen=True)
class MarkUse:
    """One mark of a collected test as pytest applied it: its name, positional and keyword arguments."""

    name: str
    args: tuple[object, ...] = ()
    kwargs: Mapping[str, object] | None = None

    @property
    def keywords(self) -> Mapping[str, object]:
        return self.kwargs or {}


@dataclass(frozen=True)
class EvidenceTest:
    """One collected test naming a rule: ``counted`` unless a ``skip`` or unconditional ``xfail`` mark excludes it
    (``reason``), ``conditional`` when a ``skipif`` or conditional ``xfail`` mark applies; ``source`` names the
    collection that reported it (``pytest`` or an evidence source)."""

    node: str
    counted: bool
    reason: str | None
    conditional: bool
    source: str = "pytest"

    def to_dict(self) -> dict[str, object]:
        """The test as an index entry."""
        return {"node": self.node, "counted": self.counted, "reason": self.reason, "conditional": self.conditional}

    def report_dict(self) -> dict[str, object]:
        """The test as a report item: the index entry and its ``source``."""
        return {**self.to_dict(), "source": self.source}

    @classmethod
    def from_dict(cls, data: object) -> EvidenceTest:
        if not isinstance(data, dict):
            raise ValueError("a test entry is not an object")
        entry: dict[str, Any] = data
        node, counted, reason, conditional = (entry.get(key) for key in ("node", "counted", "reason", "conditional"))
        if not isinstance(node, str) or not isinstance(counted, bool) or not isinstance(conditional, bool):
            raise ValueError(f"malformed test entry {entry!r}")
        if reason is not None and reason not in REASONS:
            raise ValueError(f"unknown reason {reason!r}")
        return cls(node, counted, reason, conditional)


@dataclass(frozen=True)
class EvidenceIndex:
    """The collected index: how many items the collection gathered and the tests of each canonical rule ID."""

    collected: int
    rules: Mapping[str, tuple[EvidenceTest, ...]]

    def tests(self, rule_id: str) -> tuple[EvidenceTest, ...]:
        return self.rules.get(rule_id, ())

    def to_dict(self) -> dict[str, object]:
        return {
            "version": INDEX_VERSION,
            "collected": self.collected,
            "rules": {rule: [test.to_dict() for test in tests] for rule, tests in self.rules.items()},
        }

    @classmethod
    def from_dict(cls, data: object) -> EvidenceIndex:
        """The index ``to_dict`` wrote; ``ValueError`` for any other value or another ``version``."""
        if not isinstance(data, dict):
            raise ValueError("the index is not a JSON object")
        index: dict[str, Any] = data
        if index.get("version") != INDEX_VERSION:
            raise ValueError(f"unsupported index version {index.get('version')!r}")
        collected, rules = index.get("collected"), index.get("rules")
        if not isinstance(collected, int) or isinstance(collected, bool) or collected < 0:
            raise ValueError(f"malformed collected count {collected!r}")
        if not isinstance(rules, dict):
            raise ValueError("the rules entry is not an object")
        parsed: dict[str, tuple[EvidenceTest, ...]] = {}
        for rule, tests in rules.items():
            if not isinstance(tests, list):
                raise ValueError(f"the tests of {rule} are not a list")
            parsed[rule] = tuple(EvidenceTest.from_dict(test) for test in tests)
        return cls(collected, parsed)
