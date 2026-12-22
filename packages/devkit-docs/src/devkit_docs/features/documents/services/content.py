"""Resolve interactions from the same captured texts and references as the document graph."""

from __future__ import annotations

from collections import defaultdict
from hashlib import blake2b

from devkit_docs.features.documents.models.content import Binding, Occurrence
from devkit_docs.features.documents.models.graph import Edge, Graph, Unresolved
from devkit_docs.features.documents.models.ids import Kind, kind_of
from devkit_docs.features.documents.models.model import BODY, Document, Reference
from devkit_docs.features.documents.repositories.index import DocumentIndex
from devkit_docs.features.documents.services.ux import (
    EMPTY_CELLS,
    EXITS,
    Interaction,
    StepRef,
    UxDocument,
    use_case,
    ux_document,
)


def _item(screen: UxDocument, row: Interaction) -> Binding:
    key = row.selector
    if key is None:
        return Binding(row.cells[0] if row.selector_error == "invalid" else "", reason=row.selector_error)
    matches = [item for item in screen.items if item.key == key]
    if len(matches) != 1:
        return Binding(key, key=key, reason="ambiguous" if matches else "missing")
    item = matches[0]
    return Binding(key, screen.id, screen.document.path, key, line=item.line, text=item.text)


def _unresolved(index: DocumentIndex, written: str, expected: Kind) -> str:
    kind = kind_of(written)
    if kind is None:
        return "malformed"
    if kind is not expected:
        return "wrong-kind"
    return "ambiguous" if index.declares(written) else "missing"


def _target(index: DocumentIndex, cell: str) -> Binding:
    value = cell.strip("`").strip()
    if value in EMPTY_CELLS:
        return Binding(cell, reason="absent")
    if value in EXITS:
        return Binding(cell, reason="terminal")
    found = index.canonical(value)
    if found is None:
        return Binding(cell, reason=_unresolved(index, value, Kind.UX))
    doc = found[0]
    return Binding(cell, doc.id, doc.path, reason=None if doc.kind is Kind.UX else "wrong-kind")


type _Steps = dict[str, tuple[int, str] | None]


def _declarations(index: DocumentIndex, doc: Document, text: str) -> _Steps:
    """Keep ambiguous keys distinct from absent ones, including extension keys."""
    lines = text.split("\n")
    steps: _Steps = {}
    for step in use_case(index, doc, text).steps:
        if step.key in steps:
            steps[step.key] = None
        else:
            steps[step.key] = (step.line, "\n".join(lines[step.line - 1 : step.end]))
    return steps


def _step(index: DocumentIndex, files: dict[str, str], parsed: dict[str, _Steps], ref: StepRef) -> Binding:
    found = index.canonical(ref.written)
    if found is None:
        return Binding(ref.written, key=ref.key, reason=_unresolved(index, ref.written, Kind.USECASE))
    doc = found[0]
    if doc.kind is not Kind.USECASE:
        return Binding(ref.written, doc.id, doc.path, ref.key, "wrong-kind")
    if doc.path not in parsed:
        parsed[doc.path] = _declarations(index, doc, files[doc.path])
    steps = parsed[doc.path]
    match = steps.get(ref.key)
    if match is None:
        return Binding(ref.written, doc.id, doc.path, ref.key, "ambiguous" if ref.key in steps else "missing")
    line, text = match
    return Binding(ref.written, doc.id, doc.path, ref.key, line=line, text=text)


def _capability(edge: Edge) -> Binding:
    target = edge.target
    if isinstance(target, Unresolved):
        return Binding(edge.written, reason=target.reason, fragment=edge.fragment)
    return Binding(
        edge.written,
        target.id,
        target.path,
        reason=None if kind_of(target.id) is Kind.CAPABILITY else "wrong-kind",
        fragment=edge.fragment,
        rule_error=edge.rule_error,
    )


def _capabilities(
    row: Interaction, refs: list[Reference], edges: dict[tuple[str, int], Edge]
) -> tuple[Binding, ...] | None:
    start, end = row.capability_span
    bindings = []
    for ref in refs:
        if start <= ref.start and (ref.rule_end or ref.end) <= end:
            edge = edges.get((ref.path, ref.start))
            if edge is None:
                # Every indexed body citation survives selection unless its resolved endpoint is hidden.
                return None
            bindings.append(_capability(edge))
    if not bindings and row.cells[5] not in EMPTY_CELLS:
        return (Binding(row.cells[5], reason="malformed"),)
    return tuple(bindings)


def interactions(index: DocumentIndex, graph: Graph, files: dict[str, str]) -> tuple[Occurrence, ...]:
    """Resolve against the full index and keep a row only if all resolved endpoints are visible."""
    visible = {node.path for node in graph.nodes}
    edges = {(e.source.path, e.start): e for e in graph.edges if e.field == BODY and kind_of(e.source.id) is Kind.UX}
    parsed: dict[str, _Steps] = {}
    rows = []
    for doc in index.documents:
        if doc.kind is not Kind.UX or doc.path not in visible:
            continue
        screen = ux_document(index, doc, files[doc.path])
        references: dict[int, list[Reference]] = defaultdict(list)
        for ref in doc.references:
            if ref.field == BODY:
                references[ref.line].append(ref)
        for row in screen.rows:
            capabilities = _capabilities(row, references[row.line], edges)
            if capabilities is None:
                continue
            target = _target(index, row.target_cell)
            steps = tuple(_step(index, files, parsed, pair) for pair in row.steps if pair.complete)
            if not row.step_valid or row.global_reason == "" or len(steps) != len(row.steps):
                steps += (Binding(row.step_cell, reason="malformed"),)
            if any(b.path is not None and b.path not in visible for b in (target, *steps)):
                continue
            # Keep the join key compact when detail already prints the full source locator.
            locator = f"{doc.id}\0{doc.path}\0{row.start}:{row.end}"
            rows.append(
                Occurrence(
                    source=doc.id,
                    path=doc.path,
                    line=row.line,
                    start=row.start,
                    end=row.end,
                    occurrence=blake2b(locator.encode(), digest_size=16).hexdigest(),
                    cells=row.cells,
                    trigger=row.trigger,
                    item=_item(screen, row),
                    steps=steps,
                    global_reason=row.global_reason or None,
                    target=target,
                    capabilities=capabilities,
                )
            )
    return tuple(rows)
