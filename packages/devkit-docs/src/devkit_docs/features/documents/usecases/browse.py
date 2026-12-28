"""Document browsing selections, filters and metadata queries."""

from __future__ import annotations

import re
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from importlib import metadata
from pathlib import Path

from devkit.advisory import AdvisoryError
from devkit_core.base.errors import ArgumentError
from devkit_core.base.usecase import BaseUseCase
from devkit_core.core.extensions import ExtensionFailed, call_extensions

from devkit_docs.base.errors import ListAreaNoMatchNotice, ListStatusUnknownNotice, OverlayFailedWarning
from devkit_docs.features.documents import (
    ActiveWork,
    Document,
    DocumentIndex,
    Kind,
    Reference,
    Rule,
    collect_active_work,
)
from devkit_docs.features.documents.models.ids import is_knowledge_topic, kind_of, split_citation, split_entry
from devkit_docs.features.documents.models.model import KnowledgeEntry
from devkit_docs.features.documents.repositories.index import read_only_index
from devkit_docs.features.documents.usecases.owners import EntrypointOwnersUseCase, NamespaceScope, list_order
from devkit_docs.utils.paging import check_page, page
from devkit_docs.utils.paths import normalize

_KIND_ORDER = {kind: position for position, kind in enumerate(Kind)}

# The proposal frontmatter fields ``list`` prints on proposal lines and records.
PROPOSAL_FIELDS = ("task_kind", "planning_effort", "dev_effort")
# The feedback frontmatter fields ``list`` prints on feedback lines and records.
FEEDBACK_FIELDS = ("severity", "scope", "target")


@dataclass(frozen=True)
class WhereItem:
    """One ``--where FIELD=A,B`` item: the frontmatter field, its accepted values lower-cased, the text given."""

    field: str
    values: frozenset[str]
    given: str


Where = tuple[WhereItem, ...]


def _where(given: tuple[str, ...]) -> Where:
    """Parse ``--where FIELD=A,B`` items; a missing ``=``, field or value is an ``ARGUMENT_INVALID``."""
    parsed: list[WhereItem] = []
    for item in given:
        field, equals, listed = item.partition("=")
        values = frozenset(part.strip().lower() for part in listed.split(",") if part.strip())
        if not equals or not field.strip() or not values:
            raise ArgumentError(
                f"--where {item}: expected FIELD=VALUE[,VALUE...]",
                target_files=["--where"],
                fix="Pass --where with a frontmatter field and at least one value, e.g. --where severity=critical",
            )
        parsed.append(WhereItem(field.strip(), values, item))
    return tuple(parsed)


def _field_values(value: object) -> set[str]:
    """The lower-cased texts a parsed frontmatter value matches: a scalar its text (a boolean ``true``/``false``, a
    date or timestamp its ISO 8601 form), a list the texts of its scalar elements; a mapping or ``null`` nothing."""
    if isinstance(value, list):
        return {text for element in value if not isinstance(element, list) for text in _field_values(element)}
    if value is None or isinstance(value, dict):
        return set()
    if isinstance(value, bool):
        return {"true" if value else "false"}
    if isinstance(value, date):
        return {value.isoformat().lower()}
    return {str(value).strip().lower()}


def _matches(document: Document, where: Where) -> bool:
    return all(_field_values(document.frontmatter.get(item.field)) & item.values for item in where)


def proposal_fields(document: Document) -> dict[str, str | None]:
    """``task_kind``, ``planning_effort`` and ``dev_effort`` of a proposal document (``None`` when absent); empty for
    other kinds."""
    if document.kind is not Kind.PROPOSAL:
        return {}
    return {name: _text(document.frontmatter.get(name)) or None for name in PROPOSAL_FIELDS}


def feedback_fields(document: Document) -> dict[str, str | None]:
    """``severity``, ``scope`` and ``target`` of a feedback document (``None`` when absent); empty for other kinds."""
    if document.kind is not Kind.FEEDBACK:
        return {}
    return {name: _text(document.frontmatter.get(name)) or None for name in FEEDBACK_FIELDS}


def _text(value: object) -> str:
    return str(value).strip() if value is not None and not isinstance(value, (list, dict)) else ""


OVERLAY_GROUP = "devkit.docs.status_overlay"
"""Entry-point group of the status overlays a delivery process registers: each value is a callable
``overlay(root, documents) -> {document ID: {field: text}}`` whose ``status`` replaces the shown status and whose
other fields are added to the document's ``list`` line. devkit-development adds ``planning_branch`` without changing
the recorded draft status."""

Overlay = Callable[[Path, Sequence[Document]], Mapping[str, Mapping[str, str]]]

# An overlay's field names, written unquoted as ``key=`` on the sentinel line.
OVERLAY_FIELD = re.compile(r"[a-z][a-z0-9_]*")
# The fields ``list`` already shows for a document; an overlay may replace ``status`` only.
RESERVED_FIELDS = frozenset(
    {"id", "kind", "path", "title", "area", "summary", "namespace", "historical", "tasks", "active_work"}
    | set(PROPOSAL_FIELDS)
    | set(FEEDBACK_FIELDS)
)


def _overlays(index: DocumentIndex) -> tuple[dict[str, dict[str, str]], list[AdvisoryError]]:
    """``document ID -> display fields`` of every registered status overlay, in entry-point order, with a
    ``DOCS_OVERLAY_FAILED`` warning for each overlay left out (``call_extensions`` isolates each one, ``SystemExit``
    and a failed discovery of the group included); a later overlay wins a field both set. Only the display changes; no
    document is written."""

    def call(entry: metadata.EntryPoint) -> dict[str, dict[str, str]]:
        overlay: Overlay = entry.load()
        return _overlay_result(overlay(index.root, index.documents))

    merged: dict[str, dict[str, str]] = {}
    failed: list[AdvisoryError] = []
    for outcome in call_extensions(OVERLAY_GROUP, call):
        if isinstance(outcome, ExtensionFailed):
            failed.append(_overlay_failed(outcome.name, outcome.problem))
            continue
        for document_id, fields in outcome.result.items():
            merged.setdefault(document_id, {}).update(fields)
    return merged, failed


def _overlay_result(returned: object) -> dict[str, dict[str, str]]:
    """``returned`` copied into plain dictionaries; ``ValueError`` when it is no ``{document ID: {field: text}}`` an
    overlay may give (a field name is a lower-case identifier and no field ``list`` already shows)."""
    if not isinstance(returned, Mapping):
        raise ValueError(f"returned {type(returned).__name__}, expected a mapping of document IDs to fields")
    result: dict[str, dict[str, str]] = {}
    for document_id, fields in returned.items():
        if not isinstance(document_id, str) or not isinstance(fields, Mapping):
            raise ValueError("expected a mapping of document IDs to field mappings")
        copied: dict[str, str] = {}
        for field, value in fields.items():
            if not isinstance(field, str) or not isinstance(value, str):
                raise ValueError(f"{document_id}: fields and values must be text")
            if not OVERLAY_FIELD.fullmatch(field):
                raise ValueError(f"{document_id}: the field name {field!r} is not a lower-case identifier")
            if field in RESERVED_FIELDS:
                raise ValueError(f"{document_id}: the field {field} is one list already shows")
            copied[field] = value
        result[document_id] = copied
    return result


def _overlay_failed(name: str, problem: str) -> AdvisoryError:
    return OverlayFailedWarning(f"status overlay {name} left out: {problem}", f"extension: {name}")


def shown_status(document: Document, overlays: Mapping[str, Mapping[str, str]]) -> str:
    """The status ``list`` shows: an overlay's ``status`` for the document, else its own."""
    return overlays.get(document.id, {}).get("status", document.status)


def overlay_fields(document: Document, overlays: Mapping[str, Mapping[str, str]]) -> dict[str, object]:
    """The overlay fields of the document (``status`` included); nothing without an overlay."""
    return dict(overlays.get(document.id, {}))


def _unknown_statuses(
    index: DocumentIndex, wanted: set[Kind], requested: list[str], overlays: dict[str, dict[str, str]]
) -> list[AdvisoryError]:
    """``DOCS_LIST_STATUS_UNKNOWN`` for the requested statuses that no indexed document of the wanted kinds (every
    kind when none is wanted) shows (``shown_status``), whatever its history or namespace; empty when each one
    occurs."""
    if not requested:
        return []
    known = {
        shown_status(document, overlays).lower()
        for document in index.documents
        if not wanted or document.kind in wanted
    }
    known.discard("")
    unknown = [value for value in requested if value not in known]
    if not unknown:
        return []
    kinds = " or ".join(str(kind) for kind in sorted(wanted, key=_KIND_ORDER.__getitem__))
    fix = (
        f"Pass one of the statuses these documents carry: {', '.join(sorted(known))}"
        if known
        else "No document of these kinds carries a status; drop --status"
    )
    return [
        ListStatusUnknownNotice(
            f"--status {','.join(unknown)}: no {kinds + ' ' if kinds else ''}document carries "
            f"{'this status' if len(unknown) == 1 else 'these statuses'}; the filter was applied as given",
            target_files=["--status"],
            fix=fix,
        )
    ]


def _area_notices(area: str | None, candidates: list[Document]) -> list[AdvisoryError]:
    """``DOCS_LIST_AREA_NO_MATCH`` when ``area`` is given and no document of ``candidates`` (the selection of every other
    filter, historical documents included) has an area containing it; the ``fix`` names their distinct areas,
    sorted. Empty otherwise. The evidence feature's ``EVIDENCE_AREA_NO_MATCH`` helper is not shared: ``evidence``
    depends on ``documents``, so importing it here would add a cyclic feature edge."""
    if not area:
        return []
    areas = sorted({document.area for document in candidates if document.area})
    if any(area.lower() in value.lower() for value in areas):
        return []
    fix = (
        f"Pass a text one of these areas contains: {', '.join(areas)}"
        if areas
        else "No selected document has an area; drop --area"
    )
    return [
        ListAreaNoMatchNotice(
            f"--area {area}: no area of the selected documents contains this text; the filter was applied as given",
            target_files=["--area"],
            fix=fix,
        )
    ]


def _tasks(root: Path, document: Document) -> str | None:
    """``<checked>/<total>`` of the ``tasks.md`` beside a spec, ``None`` for other kinds or without one."""
    if document.kind is not Kind.SPEC:
        return None
    tasks = root / document.path.rsplit("/", 1)[0] / "tasks.md"
    if not tasks.is_file():
        return None
    from devkit_agt.features.rules import count_tasks

    checked, total = count_tasks(tasks.read_text(encoding="utf-8", errors="replace"))
    return f"{checked}/{total}"


def parse_filter_options(where_items: tuple[str, ...], file: str | None) -> Where:
    """Validate document filters before loading the index."""
    where = _where(where_items)
    if file is not None:
        normalize(file)
    return where


@dataclass(frozen=True)
class _RefGroup:
    """The references between the requested document and the document ``id`` (``None`` when no single document
    declares it)."""

    id: str
    document: Document | None
    references: list[Reference]

    @classmethod
    def of(cls, index: DocumentIndex, other: str, references: list[Reference]) -> _RefGroup:
        found = index.canonical(other)
        return cls(other, found[0] if found is not None else None, references)

    def to_dict(self) -> dict[str, object]:
        return {
            "id": self.id,
            "path": self.document.path if self.document else None,
            "status": self.document.status if self.document else None,
            "references": [ref.to_dict() for ref in self.references],
        }


@dataclass(frozen=True)
class ResolvedRule:
    """A rule a ``<document ID>#<slug>`` argument named, with the document alias it was written with."""

    document: Document
    rule: Rule
    alias: str | None

    @property
    def id(self) -> str:
        return DocumentIndex.rule_id(self.document, self.rule)

    def to_dict(self) -> dict[str, object]:
        return {
            "id": self.id,
            "document": self.document.id,
            "slug": self.rule.slug,
            "name": self.rule.name,
            "path": self.document.path,
            "line": self.rule.line,
            "document_status": self.document.status,
            "alias": self.alias,
        }


@dataclass(frozen=True)
class ResolvedEntry:
    """A glossary entry and the alias used to name its parent, if any."""

    document: Document
    entry: KnowledgeEntry
    alias: str | None

    @property
    def id(self) -> str:
        return DocumentIndex.entry_id(self.document, self.entry)

    def to_dict(self) -> dict[str, object]:
        return {
            "id": self.id,
            "document": self.document.id,
            "path": self.document.path,
            "line": self.entry.line,
            "name": self.entry.name,
            **({"alias": self.alias} if self.alias else {}),
        }


Resolved = tuple[Document, str | None] | ResolvedRule | ResolvedEntry


def load_for_lookup(root: Path, ids: Sequence[str]) -> DocumentIndex:
    """Keep knowledge addresses read-only even when a document, key or option fails to resolve."""
    with read_only_index(any(kind_of(written.partition("#")[0]) is Kind.KNOWLEDGE for written in ids)):
        return DocumentIndex.load(root)


class ResolveDocumentsUseCase(BaseUseCase):
    """ResolveDocuments execution boundary: in argument order, each resolved document with the alias it was named by
    (``None`` for its declared ID), or the rule or entry a fragment names."""

    def execute(
        self, root: Path, ids: tuple[str, ...]
    ) -> tuple[list[Resolved], list[AdvisoryError], Sequence[AdvisoryError]]:
        index = load_for_lookup(root, ids)
        found: list[Resolved] = []
        errors: list[AdvisoryError] = []
        for written in ids:
            try:
                if split_citation(written) is not None:
                    found.append(ResolvedRule(*index.lookup_rule(written)))
                elif split_entry(written) is not None:
                    found.append(ResolvedEntry(*index.lookup_entry(written)))
                else:
                    found.append(index.lookup(written))
            except AdvisoryError as error:
                errors.append(error)
        return found, errors, index.problems


class ReferenceDocumentsUseCase(BaseUseCase):
    """ReferenceDocuments execution boundary: the references of a document or one rule or entry
    (``in``: its citations; ``out``: the references inside its extent). Returns the canonical ID of what was asked."""

    def execute(
        self, root: Path, written: str, direction: str, limit: int, offset: int
    ) -> tuple[str, list[str], list[_RefGroup], Sequence[AdvisoryError]]:
        check_page(limit, offset)
        index = load_for_lookup(root, (written,))
        if split_entry(written) is not None:
            with index.problems_on_refusal():
                document, entry, _ = index.lookup_entry(written)
            subject = index.entry_id(document, entry)
            groups = (
                index.entry_outgoing(document, entry)
                if direction == "out"
                else index.entry_incoming(document, entry.key)
            )
        elif split_citation(written) is not None:
            with index.problems_on_refusal():
                document, rule, _ = index.lookup_rule(written)
            subject = index.rule_id(document, rule)
            groups = (
                index.rule_outgoing(document, rule) if direction == "out" else index.rule_incoming(document, rule.slug)
            )
        else:
            with index.problems_on_refusal():
                document = index.resolve(written)
            subject = document.id
            groups = index.outgoing(document) if direction == "out" else index.incoming(document.id)
        keys = list(groups)
        shown = page(keys, offset, limit)
        items = [_RefGroup.of(index, key, groups[key]) for key in shown]
        return subject, keys, items, index.problems


@dataclass(frozen=True)
class ListResult:
    """``selected`` every matching document in list order, ``shown`` its page, ``hidden`` the documents that match
    every other filter but were left out as historical (``0`` with ``--history`` or ``--status``), ``active_work`` the
    overlay ``--active-work`` computed (``None`` without the option, when no provider is called)."""

    selected: list[Document]
    shown: list[Document]
    hidden: int
    tasks: dict[str, str | None]
    notices: list[AdvisoryError]
    scope: NamespaceScope
    overlays: dict[str, dict[str, str]]
    where: Where
    historical: dict[str, bool]
    active_work: ActiveWork | None = None


class ListDocumentsUseCase(BaseUseCase):
    """ListDocuments execution boundary.

    Historical documents (``DocumentIndex.is_browsing_historical``) are hidden unless ``history``; a ``status``
    filter replaces that default, so a named status shows its documents whatever their history.
    """

    def execute(
        self,
        root: Path,
        kinds: tuple[str, ...],
        status: str | None,
        area: str | None,
        file: str | None,
        history: bool,
        namespace: str | None,
        all_namespaces: bool,
        where_items: tuple[str, ...],
        offset: int,
        limit: int,
        active_work: bool = False,
        topic: str | None = None,
    ) -> ListResult:
        check_page(limit, offset)
        where = parse_filter_options(where_items, file)
        wanted = {Kind(kind) for kind in kinds}
        if topic is not None and (wanted != {Kind.KNOWLEDGE} or not is_knowledge_topic(topic)):
            raise ArgumentError(
                f"--topic {topic!r} requires knowledge alone and a valid topic other than 'materials'",
                target_files=["--topic"],
                fix="Use lowercase letters and digits in hyphen-separated words with a letter in the first word, "
                "e.g. list knowledge --topic animation",
            )
        with read_only_index(Kind.KNOWLEDGE in wanted):
            index = DocumentIndex.load(root)
            scope = NamespaceScope.of(index, namespace, all_namespaces)
            overlays, overlay_failures = _overlays(index)
            work = collect_active_work(index) if active_work else None
        requested = (
            list(dict.fromkeys(part.strip().lower() for part in status.split(",") if part.strip())) if status else []
        )
        statuses = set(requested)
        # ``--file``: the owners ``EntrypointOwnersUseCase`` selects, historical ones included so that ``--history``
        # and ``--status`` decide their visibility below as for every other filter.
        owned = (
            None
            if file is None
            else {
                document.path
                for document in EntrypointOwnersUseCase.select(index, scope, [file], historical=True)[file]
            }
        )
        candidates = [
            document
            for document in index.documents
            if (not wanted or document.kind in wanted)
            and (topic is None or document.topic == topic)
            and (not statuses or shown_status(document, overlays).lower() in statuses)
            and _matches(document, where)
            and scope.accepts(document)
            and (owned is None or document.path in owned)
        ]
        matching = [document for document in candidates if not area or area.lower() in document.area.lower()]
        # ``--active-work`` only: the providers are called, and the documents without an item are dropped before paging.
        if work is not None:
            matching = [document for document in matching if work.of(document.id)]
        everything = history or bool(statuses)
        selected = [document for document in matching if everything or not index.is_browsing_historical(document)]
        selected.sort(key=list_order)
        shown = page(selected, offset, limit)
        tasks = {document.path: _tasks(index.root, document) for document in shown}
        notices = [
            *scope.problems(index),
            *overlay_failures,
            *_unknown_statuses(index, wanted, requested, overlays),
            *_area_notices(area, candidates),
            *(work.notices if work is not None else ()),
        ]
        historical = {document.path: index.is_browsing_historical(document) for document in shown}
        return ListResult(
            selected, shown, len(matching) - len(selected), tasks, notices, scope, overlays, where, historical, work
        )
