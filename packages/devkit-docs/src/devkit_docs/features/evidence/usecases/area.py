"""``AreaRollupUseCase``: the computed rollup of one capability area (``ADR-area-rollup``,
``CAP-DOCS-document-lookup`` section 3.8).

The area's documents are the current indexed documents of the selected namespaces whose frontmatter ``area`` equals the
argument, case-insensitively and never as a substring. The rollup reports each area capability with its rule counts by
computed status and its ``entrypoints`` count, each area invariant document with the same rule counts, the area's
documents other than capabilities, every current accepted decision whose reference or parsed outcome trace
(``devkit_docs.features.documents.outcome_traces``) targets an area document or one of its rules, with the count of
those traces and how many are planned and stale, and every current operations document an area document lists in
``related_operations`` or that references an area document. Evidence (one collection over the area's capabilities and
invariant documents), active work (the ``devkit.docs.active_work`` providers) and blockers (the ``devkit.docs.blockers``
providers, ``CAP-DOCS-document-lookup`` section 3.9) and remarks (the area's volatile remarks with their signals, read
through ``devkit_docs.features.remarks.usecases.area``) are opt-in layers; without them no evidence source and no
provider runs, no remark file is read, and nothing starts a subprocess or Git. Everything is computed on the call.

``AreaRollup.to_dict`` is the one area object (the repository viewer's area endpoint and any other caller's);
``area_names`` is the one area list (the ``DOCS_AREA_UNKNOWN`` fix and ``AreaListUseCase``). ``read_only`` on both use
cases reads the parse memo (``.devkit/transient/docs/document-index.json``) without ever writing it; by default the
index load writes the memo when an entry changed.
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence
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
    definition,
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
from devkit_docs.features.remarks.usecases.area import AreaRemarksUseCase, RemarkView

ACTIVE = "active"
ACCEPTED = "accepted"
RELATED_OPERATIONS = "related_operations"
DRIFTED = "drifted"
"""The remark signal ``summary.drifted`` counts."""


@dataclass(frozen=True)
class AreaRules:
    """One area document with rules, a capability or an invariant document: its rule count and planned and partial rule
    counts by computed status, its linked and unlinked counts (``None`` without evidence), its ``entrypoints`` count
    (``None``, and no key, for a kind that declares none) and its active work (``None`` without ``active_work``)."""

    document: Document
    rules: int
    planned: int
    partial: int
    linked: int | None
    unlinked: int | None
    entrypoints: int | None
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
            **({} if self.entrypoints is None else {"entrypoints": self.entrypoints}),
            "active_work": None if self.active_work is None else [item.to_dict() for item in self.active_work],
        }


@dataclass(frozen=True)
class AreaDocument:
    """One area document other than a capability (use case, UX, design, invariant, ...) with its active work (``None``
    without ``active_work``)."""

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
    capabilities: list[AreaRules] = field(default_factory=list)
    invariants: list[AreaRules] = field(default_factory=list)
    """The invariant documents of the area with their rule counts; ``documents`` lists them too."""
    documents: list[AreaDocument] = field(default_factory=list)
    decisions: list[AreaDecision] = field(default_factory=list)
    operations: list[Document] = field(default_factory=list)
    notices: list[AdvisoryError] = field(default_factory=list)
    blockers: list[Blocker] | None = None
    """The blockers attached to at least one area document, by ID, each with only its area document IDs (``None``
    without ``blockers``)."""
    remarks: list[RemarkView] | None = None
    """The area's remarks of the selected namespaces with their signals, by remark ID (``None`` without
    ``with_remarks``)."""

    @property
    def summary(self) -> dict[str, int | None]:
        """``caps``, ``active`` and ``planned`` (capabilities by status), ``rules``, ``planned_rules``,
        ``partial_rules`` (the rules of capabilities), ``invariants``, ``invariant_rules``, ``planned_invariant_rules``,
        ``partial_invariant_rules`` (the same of invariant documents), ``docs``, ``adrs``, ``ops``, ``blockers``
        (``None`` without ``blockers``), ``remarks`` and ``drifted`` (the remarks and those with the ``drifted`` signal,
        each ``None`` without ``with_remarks``), in that order."""
        statuses = [living_status(row.document.frontmatter.get("status")) for row in self.capabilities]
        return {
            "caps": len(self.capabilities),
            "active": statuses.count(ACTIVE),
            "planned": statuses.count(PLANNED),
            "rules": sum(row.rules for row in self.capabilities),
            "planned_rules": sum(row.planned for row in self.capabilities),
            "partial_rules": sum(row.partial for row in self.capabilities),
            "invariants": len(self.invariants),
            "invariant_rules": sum(row.rules for row in self.invariants),
            "planned_invariant_rules": sum(row.planned for row in self.invariants),
            "partial_invariant_rules": sum(row.partial for row in self.invariants),
            "docs": len(self.documents),
            "adrs": len(self.decisions),
            "ops": len(self.operations),
            "blockers": None if self.blockers is None else len(self.blockers),
            "remarks": None if self.remarks is None else len(self.remarks),
            "drifted": None
            if self.remarks is None
            else sum(1 for view in self.remarks if DRIFTED in view.signal_names),
        }

    def to_dict(self) -> dict[str, object]:
        """The area object: ``area``, ``summary``, ``capabilities``, ``invariants``, ``documents``, ``decisions``,
        ``operations``, ``blockers`` (``None`` without ``blockers``), ``remarks`` (``None`` without ``with_remarks``,
        else ``{"id", "kind", "signals", "renewals", "path"}`` per remark by ID, ``signals`` the signal names) and
        ``notices``, in that order. A later layer adds its key here, so every caller keeps receiving the same object."""
        return {
            "area": self.area,
            "summary": self.summary,
            "capabilities": [row.to_dict() for row in self.capabilities],
            "invariants": [row.to_dict() for row in self.invariants],
            "documents": [row.to_dict() for row in self.documents],
            "decisions": [row.to_dict() for row in self.decisions],
            "operations": [
                {"id": document.id, "status": document.status, "path": document.path} for document in self.operations
            ],
            "blockers": None if self.blockers is None else [blocker.to_dict() for blocker in self.blockers],
            "remarks": None if self.remarks is None else [_remark(view) for view in self.remarks],
            "notices": [notice.to_dict() for notice in self.notices],
        }


def _remark(view: RemarkView) -> dict[str, object]:
    remark = view.remark
    return {
        "id": remark.id,
        "kind": remark.kind,
        "signals": view.signal_names,
        "renewals": remark.renewals,
        "path": remark.path,
    }


def _read_only(path: Path) -> str:
    """Strict UTF-8, as the index's default reader; a reader other than the default makes ``DocumentIndex.load``
    read the parse memo without writing it."""
    return path.read_text(encoding="utf-8")


def _load(root: Path, read_only: bool) -> DocumentIndex:
    return DocumentIndex.load(root, read=_read_only) if read_only else DocumentIndex.load(root)


def _selected(index: DocumentIndex, namespace: str | None, all_namespaces: bool) -> list[Document]:
    """The documents of ``index`` in the selected namespaces (``namespace`` / ``all_namespaces``, else the current
    directory's), historical ones included. ``all_namespaces`` never reads the current directory."""
    namespaces = read_docs_config(index.root).namespaces
    cwd = index.root if all_namespaces else Path.cwd()
    selection = select(namespaces, index.root, cwd, namespace, all_namespaces)
    namespace_of = namespace_resolver(index, namespaces)
    return [document for document in index.documents if selection.matches(namespace_of(document))]


def area_names(documents: Iterable[Document]) -> list[str]:
    """The distinct non-empty ``area`` values of ``documents``, case kept, sorted case-insensitively."""
    return sorted({document.area for document in documents if document.area}, key=str.lower)


def _entrypoints(document: Document) -> int:
    value = document.frontmatter.get("entrypoints")
    if isinstance(value, str):
        return 1 if value.strip() else 0
    return sum(1 for item in value if isinstance(item, str) and item.strip()) if isinstance(value, list) else 0


def _unknown(area: str, selected: Sequence[Document]) -> AreaUnknownError:
    areas = area_names(selected)
    fix = (
        f"Pass one of the areas the selected documents carry: {', '.join(areas)}"
        if areas
        else "No selected document has an area; check the namespace selection"
    )
    return AreaUnknownError(f"no document has the area {area}", target_files=[area], fix=fix)


class AreaRollupUseCase(BaseUseCase):
    """AreaRollup execution boundary: the rollup of ``area`` over the selected namespaces (``namespace`` /
    ``all_namespaces``, else the current directory's), with evidence counts when ``with_evidence``, active work
    when ``active_work``, blockers when ``blockers`` and remarks when ``with_remarks``. ``DOCS_AREA_UNKNOWN`` when no selected document, historical
    ones included, has the area; ``read_only`` never writes the parse memo."""

    def __init__(
        self, collect: CollectEvidenceUseCase | None = None, remarks: AreaRemarksUseCase | None = None
    ) -> None:
        self._collect = collect or CollectEvidenceUseCase()
        self._remarks = remarks

    def execute(
        self,
        root: Path,
        area: str,
        *,
        with_evidence: bool = False,
        active_work: bool = False,
        blockers: bool = False,
        with_remarks: bool = False,
        namespace: str | None = None,
        all_namespaces: bool = False,
        read_only: bool = False,
    ) -> AreaRollup:
        index = _load(root, read_only)
        with index.problems_on_refusal():
            selected = _selected(index, namespace, all_namespaces)
            wanted = area.strip().lower()
            carrying = [document for document in selected if document.area.lower() == wanted]
            if not carrying:
                raise _unknown(area, selected)
        notices: list[AdvisoryError] = list(index.problems)
        members = [document for document in carrying if not index.is_browsing_historical(document)]
        member_ids = {document.id for document in members}
        order = {row.kind: position for position, row in enumerate(definitions())}
        capabilities = sorted((d for d in members if d.kind is Kind.CAPABILITY), key=lambda d: d.id)
        invariants = sorted((d for d in members if d.kind is Kind.INVARIANT), key=lambda d: d.id)
        others = sorted(
            (d for d in members if d.kind is not Kind.CAPABILITY), key=lambda d: (order.get(d.kind, len(order)), d.id)
        )
        evidence = self._evidence(index, [*capabilities, *invariants], notices) if with_evidence else None
        work = collect_active_work(index) if active_work else None
        if work is not None:
            notices.extend(work.notices)
        held = _blockers(index, member_ids, notices) if blockers else None
        remarks = self._area_remarks(index, area, namespace, all_namespaces, notices) if with_remarks else None
        current = [d for d in selected if not index.is_browsing_historical(d)]
        return AreaRollup(
            carrying[0].area,
            [self._rules(document, evidence, work.of(document.id) if work else None) for document in capabilities],
            [self._rules(document, evidence, work.of(document.id) if work else None) for document in invariants],
            [AreaDocument(document, work.of(document.id) if work else None) for document in others],
            _decisions(index, current, member_ids),
            _operations(index, current, members, member_ids),
            notices,
            held,
            remarks,
        )

    def _area_remarks(
        self,
        index: DocumentIndex,
        area: str,
        namespace: str | None,
        all_namespaces: bool,
        notices: list[AdvisoryError],
    ) -> list[RemarkView]:
        """The remarks of ``area`` in the selected namespaces, by remark ID; their ``REMARK_INVALID`` warnings join
        ``notices``."""
        reader = self._remarks or AreaRemarksUseCase()
        report = reader.execute(index, area, namespace=namespace, all_namespaces=all_namespaces)
        notices.extend(report.notices)
        return sorted(report.remarks, key=lambda view: (view.remark.id, view.remark.path))

    def _evidence(
        self, index: DocumentIndex, documents: Sequence[Document], notices: list[AdvisoryError]
    ) -> EvidenceIndex | None:
        if not documents:
            return None
        try:
            evidence = self._collect.execute(index.root, index, {document.id for document in documents})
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
    def _rules(document: Document, evidence: EvidenceIndex | None, work: tuple[WorkItem, ...] | None) -> AreaRules:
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
        return AreaRules(
            document,
            len(statuses),
            statuses.count(PLANNED),
            statuses.count(PARTIAL),
            statuses.count(LINKED) if evidence is not None else None,
            statuses.count(UNLINKED) if evidence is not None else None,
            _entrypoints(document) if definition(document.kind).entrypoints else None,
            work,
        )


class AreaListUseCase(BaseUseCase):
    """AreaList execution boundary: ``area_names`` of the selected namespaces' documents (``namespace`` /
    ``all_namespaces``, else the current directory's), historical ones included, as the ``DOCS_AREA_UNKNOWN`` fix
    lists them; ``read_only`` never writes the parse memo."""

    def execute(
        self, root: Path, *, namespace: str | None = None, all_namespaces: bool = False, read_only: bool = False
    ) -> list[str]:
        index = _load(root, read_only)
        with index.problems_on_refusal():
            return area_names(_selected(index, namespace, all_namespaces))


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
