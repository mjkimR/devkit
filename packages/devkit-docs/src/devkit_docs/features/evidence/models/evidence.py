"""The records of contract evidence: a collected test's marks, its evidence entry and the collected index.

The index is the JSON object ``--contract-index PATH`` writes after a ``--collect-only`` run
(``CAP-DOCS-contract-evidence``)::

    {"version": 1, "collected": <items collected>,
     "rules": {"<document ID>#<slug>": [{"node": ..., "counted": true, "reason": null, "conditional": false}, ...]},
     "invalid": [{"node": ..., "argument": ..., "code": ..., "message": ...}, ...]}

Rule IDs are canonical (a marker written with a document alias is listed under the current document ID); each rule's
tests keep collection order. ``invalid`` lists every invalid or unresolved marker argument in collection order
(``ADR-warning-contract-validation``); the plugin always writes it and a reader accepts an index without it. Nothing
stores the index: it exists only as the file the option names. An evidence source writes the same object with its
rule IDs as its tests write them (``CAP-DOCS-contract-evidence`` section 3.7).
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from devkit.advisory import AdvisoryError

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
class InvalidLink:
    """One invalid or unresolved ``contract`` marker argument, or a dropped ``rules`` key or ``invalid`` item of an
    evidence source: the test's node ID, the argument or key as shown, and the code and message of its error; its link
    was dropped. ``source`` names the collection that wrote it and is not part of the index format."""

    node: str
    argument: str
    code: str
    message: str
    source: str = "pytest"

    def to_dict(self) -> dict[str, object]:
        return {"node": self.node, "argument": self.argument, "code": self.code, "message": self.message}

    @classmethod
    def from_dict(cls, data: object) -> InvalidLink:
        if not isinstance(data, dict):
            raise ValueError("an invalid entry is not an object")
        entry: dict[str, Any] = data
        values = [entry.get(key) for key in ("node", "argument", "code", "message")]
        if not all(isinstance(value, str) for value in values):
            raise ValueError(f"malformed invalid entry {entry!r}")
        node, argument, code, message = values
        return cls(node, argument, code, message)  # type: ignore[arg-type]


@dataclass(frozen=True)
class UnavailableSource:
    """An evidence source that could not run on this host (``ADR-unavailable-evidence-source``): its name, the
    canonical capability IDs of its scope (``None``: every document) and its ``EVIDENCE_SOURCE_UNAVAILABLE``
    warning."""

    name: str
    capabilities: tuple[str, ...] | None
    notice: AdvisoryError

    def covers(self, document_id: str) -> bool:
        """Whether a rule of ``document_id`` lies in the scope of this source."""
        return self.capabilities is None or document_id in self.capabilities


@dataclass(frozen=True)
class EvidenceIndex:
    """The collected index: how many items the collection gathered, the tests of each canonical rule ID and the
    invalid marker arguments and source keys whose links were dropped. ``unavailable`` lists the sources that could not
    run on this host; like ``InvalidLink.source`` it is not part of the index format."""

    collected: int
    rules: Mapping[str, tuple[EvidenceTest, ...]]
    invalid: tuple[InvalidLink, ...] = ()
    unavailable: tuple[UnavailableSource, ...] = ()

    def uncollected(self, document_id: str) -> bool:
        """Whether an unavailable source's scope holds ``document_id``, so its untested rules have no status."""
        return any(source.covers(document_id) for source in self.unavailable)

    def tests(self, rule_id: str) -> tuple[EvidenceTest, ...]:
        return self.rules.get(rule_id, ())

    def to_dict(self) -> dict[str, object]:
        return {
            "version": INDEX_VERSION,
            "collected": self.collected,
            "rules": {rule: [test.to_dict() for test in tests] for rule, tests in self.rules.items()},
            "invalid": [item.to_dict() for item in self.invalid],
        }

    @classmethod
    def from_dict(cls, data: object) -> EvidenceIndex:
        """The index ``to_dict`` wrote, ``invalid`` optional; ``ValueError`` for any other value or another
        ``version``."""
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
        invalid = index.get("invalid", [])
        if not isinstance(invalid, list):
            raise ValueError("the invalid entry is not a list")
        return cls(collected, parsed, tuple(InvalidLink.from_dict(item) for item in invalid))
