"""``devkit docs evidence``: per capability rule, the collected tests that count as its evidence and its computed
status, per area the status counts, a warning per invalid marker argument or source key and per unavailable source,
and a notice per planned rule with a counted test (``ADR-computed-rule-status``, ``ADR-bare-planned-markers``,
``ADR-opt-in-contract-links``, ``ADR-warning-contract-validation``, ``ADR-warning-source-keys``,
``ADR-unavailable-evidence-source``)."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from devkit.advisory import AdvisoryError
from devkit_core.base.errors import ArgumentError
from devkit_core.base.usecase import BaseUseCase

from devkit_docs.features.documents import Document, DocumentIndex, Kind, Rule
from devkit_docs.features.documents.models.ids import split_citation
from devkit_docs.features.evidence.models.errors import EvidenceAreaNoMatchNotice, EvidenceMarkerInvalidWarning
from devkit_docs.features.evidence.models.evidence import EvidenceTest, InvalidLink
from devkit_docs.features.evidence.models.source import PYTEST
from devkit_docs.features.evidence.repositories.collection import git_head
from devkit_docs.features.evidence.services.status import (
    RETIRED,
    STATUSES,
    planned_document,
    planned_linked,
    scoped_status,
)
from devkit_docs.features.evidence.usecases.collect import CollectEvidenceUseCase
from devkit_docs.utils.paging import page


@dataclass(frozen=True)
class RuleEvidence:
    """One selected rule with its record and collected tests; ``named`` when an ``ID`` argument named the rule
    itself, ``path`` the workspace-relative path of its document and ``area`` its capability's ``area``;
    ``uncollected_scope`` when an unavailable source's scope holds its capability."""

    id: str
    document: str
    rule: Rule
    tests: tuple[EvidenceTest, ...]
    named: bool
    path: str = ""
    area: str = ""
    planned: bool = False  # its capability is ``status: planned``, so the rule is planned
    uncollected_scope: bool = False

    @property
    def status(self) -> str | None:
        """The computed status; ``None`` only for an uncollected rule (an unavailable source's scope, no counted test
        and no ``planned`` or ``partial`` marker)."""
        return scoped_status(self.rule, self.tests, planned=self.planned, uncollected=self.uncollected_scope)

    @property
    def uncollected(self) -> bool:
        return self.status is None

    @property
    def marker(self) -> str | None:
        return self.rule.marker

    @property
    def counted(self) -> int:
        return sum(test.counted for test in self.tests)

    @property
    def excluded(self) -> int:
        return sum(not test.counted for test in self.tests)

    @property
    def conditional(self) -> int:
        return sum(test.conditional for test in self.tests)

    def to_dict(self) -> dict[str, object]:
        return {
            "id": self.id,
            "document": self.document,
            "status": self.status,
            "marker": self.marker,
            "tests": [test.report_dict() for test in self.tests],
        }


@dataclass(frozen=True)
class EvidenceReport:
    """``selected`` every rule of the selection in report order, ``shown`` its page, ``collected`` how many items
    the collection gathered, ``head`` the workspace commit (``None`` outside Git)."""

    head: str | None
    selected: list[RuleEvidence]
    shown: list[RuleEvidence]
    collected: int
    notices: Sequence[AdvisoryError]

    @property
    def covered(self) -> int:
        return sum(1 for rule in self.selected if rule.counted)

    @property
    def uncollected(self) -> int:
        """How many selected rules have no status because a source of their scope is unavailable."""
        return sum(1 for rule in self.selected if rule.uncollected)

    @property
    def uncovered(self) -> int:
        """How many selected rules have no counted test, the uncollected ones left out."""
        return len(self.selected) - self.covered - self.uncollected

    @property
    def statuses(self) -> dict[str, int]:
        """How many selected rules have each status, every status present."""
        return _counts(self.selected)

    @property
    def areas(self) -> list[tuple[str, int, dict[str, int]]]:
        """Per capability ``area`` of the selection, sorted with an empty area first: the area, how many selected
        rules it holds and how many have each status."""
        grouped: dict[str, list[RuleEvidence]] = {}
        for rule in self.selected:
            grouped.setdefault(rule.area, []).append(rule)
        return [(area, len(rules), _counts(rules)) for area, rules in sorted(grouped.items())]


def _counts(rules: Sequence[RuleEvidence]) -> dict[str, int]:
    """How many of ``rules`` have each status, every status present in summary order; an uncollected rule counts for
    none."""
    counts = dict.fromkeys(STATUSES, 0)
    for rule in rules:
        if rule.status is not None:
            counts[rule.status] += 1
    return counts


Selected = tuple[Document, Rule, bool]


def _check_page(limit: int, offset: int) -> None:
    if limit < 0 or offset < 0:
        raise ArgumentError(
            f"--limit {limit} --offset {offset}: must not be negative",
            target_files=["--limit", "--offset"],
            fix="Pass --limit 0 or more (0 returns every rule) and --offset 0 or more",
        )


def _check_statuses(statuses: Sequence[str]) -> None:
    unknown = [status for status in statuses if status not in STATUSES]
    if not unknown:
        return
    retired = [RETIRED[status] for status in dict.fromkeys(unknown) if status in RETIRED]
    accepted = f"Pass --status with one of: {', '.join(STATUSES)}"
    raise ArgumentError(
        f"--status {', '.join(unknown)}: not a rule status",
        target_files=["--status"],
        fix="; ".join([*retired, accepted]),
    )


def _marker_notices(invalid: Sequence[InvalidLink]) -> list[AdvisoryError]:
    """One ``EVIDENCE_MARKER_INVALID`` per dropped link of the collected index, in index order: an invalid marker
    argument of the pytest run, or a key or ``invalid`` item of an evidence source, which the message names."""
    return [_marker_notice(item) for item in invalid]


def _marker_notice(item: InvalidLink) -> AdvisoryError:
    if item.source == PYTEST:
        return EvidenceMarkerInvalidWarning(
            f"contract marker argument {item.argument} is invalid ({item.code}): {item.message}; its link was dropped",
            target_files=[item.node],
        )
    return EvidenceMarkerInvalidWarning(
        f"source {item.source}: rule key {item.argument} is invalid ({item.code}): {item.message}; its link was dropped",
        target_files=[item.node],
        fix=EvidenceMarkerInvalidWarning.source_fix,
    )


def _rules(document: Document) -> list[Rule]:
    """The rules of a capability that have an ID (a rule whose name yields no slug has none)."""
    return [rule for rule in document.rules if rule.slug]


def _select(index: DocumentIndex, ids: Sequence[str]) -> list[Selected]:
    """The rules ``ids`` name (a capability ID: all its rules; a rule ID: that rule, ``named``), or the rules of every
    current capability when there is none; lookup errors propagate with the index problems attached."""
    if not ids:
        return [
            (document, rule, False)
            for document in index.documents
            if document.kind is Kind.CAPABILITY and not index.is_browsing_historical(document)
            for rule in _rules(document)
        ]
    selected: list[Selected] = []
    for written in ids:
        with index.problems_on_refusal():
            if split_citation(written) is not None:
                document, rule, _ = index.lookup_rule(written)
                selected.append((document, rule, True))
                continue
            document = index.resolve(written)
            if document.kind is not Kind.CAPABILITY:
                raise ArgumentError(
                    f"{written} is a {document.kind} document; evidence is reported for capabilities and their rules",
                    target_files=[written],
                    fix="Pass a capability ID (CAP-...) or a rule ID <CAP ID>#<slug>",
                )
            selected.extend((document, rule, False) for rule in _rules(document))
    return selected


def _ordered(selected: list[Selected]) -> list[Selected]:
    """``selected`` by capability ID, then rule order, each rule once (``named`` when any argument named it)."""
    merged: dict[str, Selected] = {}
    for document, rule, named in selected:
        key = DocumentIndex.rule_id(document, rule)
        earlier = merged.get(key)
        merged[key] = (document, rule, named or (earlier is not None and earlier[2]))
    return sorted(merged.values(), key=lambda item: (item[0].id, item[1].line))


def _planned_linked(rules: Sequence[RuleEvidence]) -> list[AdvisoryError]:
    """One ``RULE_PLANNED_LINKED`` per ``planned``-marked rule of ``rules`` (the selection after filtering, before
    paging) that has a counted test, in report order."""
    return [
        notice for rule in rules if (notice := planned_linked(rule.id, rule.rule, rule.tests, rule.path)) is not None
    ]


def _area_notices(area: str | None, selected: list[Selected]) -> list[AdvisoryError]:
    """``EVIDENCE_AREA_NO_MATCH`` when ``area`` is given and no capability of ``selected`` (the selection before the
    area filter) has an area containing it; the ``fix`` names their distinct areas, sorted. Empty otherwise."""
    if not area:
        return []
    areas = sorted({document.area for document, _, _ in selected if document.area})
    if any(area.lower() in value.lower() for value in areas):
        return []
    fix = (
        f"Pass a text one of these areas contains: {', '.join(areas)}"
        if areas
        else "No selected capability has an area; drop --area"
    )
    return [
        EvidenceAreaNoMatchNotice(
            f"--area {area}: no area of the selected capabilities contains this text; the filter was applied as given",
            target_files=["--area"],
            fix=fix,
        )
    ]


class EvidenceReportUseCase(BaseUseCase):
    """EvidenceReport execution boundary. The ``ID`` arguments resolve before the collection runs, so a wrong ID
    costs no collection; ``area`` keeps capabilities whose ``area`` contains the text (``EVIDENCE_AREA_NO_MATCH``
    when it keeps none), ``uncovered`` the rules with no counted test and ``statuses`` (when given) the rules whose
    computed status is one of them, before paging (an unknown or retired status fails before the index loads). Each
    invalid marker argument or source key the collected index lists adds ``EVIDENCE_MARKER_INVALID``, whatever the
    selection. Only the evidence sources the capabilities of the selection after ``ID`` arguments and ``area`` route to
    run (``uncovered`` and ``statuses`` never narrow them); each unavailable one adds its
    ``EVIDENCE_SOURCE_UNAVAILABLE`` and leaves the untested rules of its scope uncollected."""

    STATUSES: tuple[str, ...] = STATUSES
    """The values ``statuses`` accepts, in summary order."""

    def __init__(self, collect: CollectEvidenceUseCase | None = None) -> None:
        self._collect = collect or CollectEvidenceUseCase()

    def execute(
        self,
        root: Path,
        ids: Sequence[str],
        area: str | None,
        uncovered: bool,
        offset: int,
        limit: int,
        statuses: Sequence[str] = (),
    ) -> EvidenceReport:
        _check_page(limit, offset)
        _check_statuses(statuses)
        index = DocumentIndex.load(root)
        candidates = _ordered(_select(index, ids))
        selected = [item for item in candidates if not area or area.lower() in item[0].area.lower()]
        evidence = self._collect.execute(index.root, index, {document.id for document, _, _ in selected})
        rules = [
            RuleEvidence(
                rule_id,
                document.id,
                rule,
                evidence.tests(rule_id),
                named,
                document.path,
                document.area,
                planned_document(document),
                evidence.uncollected(document.id),
            )
            for document, rule, named in selected
            for rule_id in (DocumentIndex.rule_id(document, rule),)
        ]
        if uncovered:
            rules = [rule for rule in rules if not rule.counted and not rule.uncollected]
        if statuses:
            rules = [rule for rule in rules if rule.status in statuses]
        return EvidenceReport(
            git_head(index.root),
            rules,
            page(rules, offset, limit),
            evidence.collected,
            [
                *index.problems,
                *_area_notices(area, candidates),
                *_marker_notices(evidence.invalid),
                *(source.notice for source in evidence.unavailable),
                *_planned_linked(rules),
            ],
        )
