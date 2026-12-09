"""``devkit docs area``: the computed rollup of one capability area (``ADR-area-rollup``,
``CAP-DOCS-document-lookup`` section 3.8).

The area's documents are the current indexed documents of the selected namespaces whose frontmatter ``area`` equals
the argument, case-insensitively and never as a substring. The rollup reports each area capability with its rule
counts by computed status and its ``entrypoints`` count, the area's other documents, every current accepted decision
whose reference or parsed outcome trace (``devkit_docs.features.documents.outcome_traces``) targets an area document
or one of its rules, with the count of those traces and how many are planned and stale, and every current operations
document an area document lists in ``related_operations`` or that references an area document. Evidence (one
collection over the area's capabilities), active work (the ``devkit.docs.active_work`` providers) and blockers (the
``devkit.docs.blockers`` providers, ``CAP-DOCS-document-lookup`` section 3.9) are opt-in layers; without them no
evidence source and no provider runs. Everything is computed on the call; nothing is written.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field, replace
from pathlib import Path

from devkit.advisory import AdvisoryError
from devkit_core.base.usecase import BaseUseCase

from devkit_docs.base.errors import AreaUnknownError
from devkit_docs.features.documents import (
    PARTIAL,
    PLANNED,
    STALE,
    Blocker,
    Document,
    DocumentIndex,
    Kind,
    WorkItem,
    collect_active_work,
    collect_blockers,
    decision_traces,
    definitions,
    living_status,
    targets_into,
    trace_state,
)
from devkit_docs.features.documents.repositories.config import read_docs_config
from devkit_docs.features.documents.services.namespaces import namespace_resolver, select
from devkit_docs.features.evidence.models.errors import UNCOLLECTED_CAUSES, RuleEvidenceUncollectedWarning
from devkit_docs.features.evidence.models.evidence import EvidenceIndex
from devkit_docs.features.evidence.services.status import LINKED, UNLINKED, planned_document, scoped_status
from devkit_docs.features.evidence.usecases.collect import CollectEvidenceUseCase

ACTIVE = "active"
ACCEPTED = "accepted"
RELATED_OPERATIONS = "related_operations"


@dataclass(frozen=True)
class AreaCapability:
    """One area capability: its rule count and planned and partial rule counts by computed status, its linked and
    unlinked counts (``None`` without evidence), its ``entrypoints`` count and its active work (``None`` without
    ``--active-work``)."""

    document: Document
    rules: int
    planned: int
    partial: int
    linked: int | None
    unlinked: int | None
    entrypoints: int
    active_work: tuple[WorkItem, ...] | None

    def to_dict(self) -> dict[str, object]:
        return {
            "id": self.document.id,
            "status": self.document.status,
            "path": self.document.path,
            "rules": self.rules,
            "planned": self.planned,
            "partial": self.partial,
            "linked": self.linked,
            "unlinked": self.unlinked,
            "entrypoints": self.entrypoints,
            "active_work": None if self.active_work is None else [item.to_dict() for item in self.active_work],
        }


@dataclass(frozen=True)
class AreaDocument:
    """One other area document (use case, UX, design, domain, ...) with its active work (``None`` without
    ``--active-work``)."""

    document: Document
    active_work: tuple[WorkItem, ...] | None

    def to_dict(self) -> dict[str, object]:
        return {
            "id": self.document.id,
            "kind": str(self.document.kind),
            "status": self.document.status,
            "path": self.document.path,
            "active_work": None if self.active_work is None else [item.to_dict() for item in self.active_work],
        }


@dataclass(frozen=True)
class AreaDecision:
    """One related accepted decision with the count of its outcome traces into the area and how many are planned
    and stale."""

    document: Document
    traces: int
    planned_traces: int
    stale_traces: int

    def to_dict(self) -> dict[str, object]:
        return {
            "id": self.document.id,
            "status": self.document.status,
            "path": self.document.path,
            "traces": self.traces,
            "planned_traces": self.planned_traces,
            "stale_traces": self.stale_traces,
        }


@dataclass(frozen=True)
class AreaRollup:
    """The rollup of ``area`` (the frontmatter value as the first area document writes it)."""

    area: str
    capabilities: list[AreaCapability] = field(default_factory=list)
    documents: list[AreaDocument] = field(default_factory=list)
    decisions: list[AreaDecision] = field(default_factory=list)
    operations: list[Document] = field(default_factory=list)
    notices: list[AdvisoryError] = field(default_factory=list)
    blockers: list[Blocker] | None = None
    """The blockers attached to at least one area document, by ID, each with only its area document IDs (``None``
    without ``--blockers``)."""

    @property
    def summary(self) -> dict[str, int | None]:
        """``caps``, ``active`` and ``planned`` (capabilities by status), ``rules``, ``planned_rules``,
        ``partial_rules``, ``docs``, ``adrs``, ``ops`` and ``blockers`` (``None`` without ``--blockers``), in that
        order."""
        statuses = [living_status(row.document.frontmatter.get("status")) for row in self.capabilities]
        return {
            "caps": len(self.capabilities),
            "active": statuses.count(ACTIVE),
            "planned": statuses.count(PLANNED),
            "rules": sum(row.rules for row in self.capabilities),
            "planned_rules": sum(row.planned for row in self.capabilities),
            "partial_rules": sum(row.partial for row in self.capabilities),
            "docs": len(self.documents),
            "adrs": len(self.decisions),
            "ops": len(self.operations),
            "blockers": None if self.blockers is None else len(self.blockers),
        }


def _entrypoints(document: Document) -> int:
    value = document.frontmatter.get("entrypoints")
    if isinstance(value, str):
        return 1 if value.strip() else 0
    return sum(1 for item in value if isinstance(item, str) and item.strip()) if isinstance(value, list) else 0


def _unknown(area: str, selected: Sequence[Document]) -> AreaUnknownError:
    areas = sorted({document.area for document in selected if document.area}, key=str.lower)
    fix = (
        f"Pass one of the areas the selected documents carry: {', '.join(areas)}"
        if areas
        else "No selected document has an area; check --namespace or --all-namespaces"
    )
    return AreaUnknownError(f"no document has the area {area}", target_files=[area], fix=fix)


class AreaRollupUseCase(BaseUseCase):
    """AreaRollup execution boundary: the rollup of ``area`` over the selected namespaces (``namespace`` /
    ``all_namespaces``, else the current directory's), with evidence counts when ``with_evidence``, active work
    when ``active_work`` and blockers when ``blockers``. ``DOCS_AREA_UNKNOWN`` when no selected document, historical ones included, has the area."""

    def __init__(self, collect: CollectEvidenceUseCase | None = None) -> None:
        self._collect = collect or CollectEvidenceUseCase()

    def execute(
        self,
        root: Path,
        area: str,
        *,
        with_evidence: bool = False,
        active_work: bool = False,
        blockers: bool = False,
        namespace: str | None = None,
        all_namespaces: bool = False,
    ) -> AreaRollup:
        index = DocumentIndex.load(root)
        with index.problems_on_refusal():
            namespaces = read_docs_config(index.root).namespaces
            selection = select(namespaces, index.root, Path.cwd(), namespace, all_namespaces)
            namespace_of = namespace_resolver(index, namespaces)
            selected = [document for document in index.documents if selection.matches(namespace_of(document))]
            wanted = area.strip().lower()
            carrying = [document for document in selected if document.area.lower() == wanted]
            if not carrying:
                raise _unknown(area, selected)
        notices: list[AdvisoryError] = list(index.problems)
        members = [document for document in carrying if not index.is_browsing_historical(document)]
        member_ids = {document.id for document in members}
        order = {row.kind: position for position, row in enumerate(definitions())}
        capabilities = sorted((d for d in members if d.kind is Kind.CAPABILITY), key=lambda d: d.id)
        others = sorted(
            (d for d in members if d.kind is not Kind.CAPABILITY), key=lambda d: (order.get(d.kind, len(order)), d.id)
        )
        evidence = self._evidence(index, capabilities, notices) if with_evidence else None
        work = collect_active_work(index) if active_work else None
        if work is not None:
            notices.extend(work.notices)
        held = _blockers(index, member_ids, notices) if blockers else None
        current = [d for d in selected if not index.is_browsing_historical(d)]
        return AreaRollup(
            carrying[0].area,
            [self._capability(document, evidence, work.of(document.id) if work else None) for document in capabilities],
            [AreaDocument(document, work.of(document.id) if work else None) for document in others],
            _decisions(index, current, member_ids),
            _operations(index, current, members, member_ids),
            notices,
            held,
        )

    def _evidence(
        self, index: DocumentIndex, capabilities: Sequence[Document], notices: list[AdvisoryError]
    ) -> EvidenceIndex | None:
        if not capabilities:
            return None
        try:
            evidence = self._collect.execute(index.root, index, {document.id for document in capabilities})
        except UNCOLLECTED_CAUSES as cause:
            notices.append(
                RuleEvidenceUncollectedWarning(
                    f"rule evidence was not collected ({cause.code}): {cause.message}", fix=cause.fix
                )
            )
            return None
        notices.extend(source.notice for source in evidence.unavailable)
        return evidence

    @staticmethod
    def _capability(
        document: Document, evidence: EvidenceIndex | None, work: tuple[WorkItem, ...] | None
    ) -> AreaCapability:
        planned = planned_document(document)
        uncollected = evidence is not None and evidence.uncollected(document.id)
        statuses = [
            scoped_status(
                rule,
                evidence.tests(DocumentIndex.rule_id(document, rule)) if evidence is not None else None,
                planned=planned,
                uncollected=uncollected,
            )
            for rule in document.rules
            if rule.slug
        ]
        return AreaCapability(
            document,
            len(statuses),
            statuses.count(PLANNED),
            statuses.count(PARTIAL),
            statuses.count(LINKED) if evidence is not None else None,
            statuses.count(UNLINKED) if evidence is not None else None,
            _entrypoints(document),
            work,
        )


def _blockers(index: DocumentIndex, member_ids: set[str], notices: list[AdvisoryError]) -> list[Blocker]:
    """The blockers of every provider with at least one area document, by ID, each restricted to its area documents;
    the providers' notices join ``notices``."""
    found = collect_blockers(index)
    notices.extend(found.notices)
    held: list[Blocker] = []
    for blocker in found.items:
        documents = tuple(document for document in blocker.documents if document in member_ids)
        if documents:
            held.append(replace(blocker, documents=documents))
    return held


def _decisions(index: DocumentIndex, current: Sequence[Document], member_ids: set[str]) -> list[AreaDecision]:
    """Every current accepted decision with a reference or an outcome trace into the area, by ID."""
    accepted = [d for d in current if d.kind is Kind.DECISION and d.status.lower() == ACCEPTED]
    traces = decision_traces(index, accepted)
    found: list[AreaDecision] = []
    for document in sorted(accepted, key=lambda d: d.id):
        into = [trace for trace in traces[document.id] if targets_into(index, trace, member_ids)]
        referenced = any(target in member_ids for target in index.outgoing(document))
        if not (into or referenced):
            continue
        states = [trace_state(index, trace) for trace in into]
        found.append(AreaDecision(document, len(into), states.count(PLANNED), states.count(STALE)))
    return found


def _operations(
    index: DocumentIndex, current: Sequence[Document], members: Sequence[Document], member_ids: set[str]
) -> list[Document]:
    """Every current operations document an area document lists in ``related_operations`` or that references an
    area document, by ID."""
    listed = {
        index.canonical_id(ref.target)
        for document in members
        for ref in document.references
        if ref.field == RELATED_OPERATIONS
    }
    return sorted(
        (
            d
            for d in current
            if d.kind is Kind.OPERATIONS and (d.id in listed or any(t in member_ids for t in index.outgoing(d)))
        ),
        key=lambda d: d.id,
    )
