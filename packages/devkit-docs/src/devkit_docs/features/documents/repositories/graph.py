"""Project indexed references and decision metadata into a selected document graph."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import yaml
from devkit_core.core.frontmatter import locate

from devkit_docs.features.documents.models.graph import Edge, Graph, Node, Unresolved, View
from devkit_docs.features.documents.models.ids import Kind, is_rule_slug, is_word_led_slug, kind_of
from devkit_docs.features.documents.models.model import BODY, Document, Reference, is_unit_anchor
from devkit_docs.features.documents.models.parse import field_node
from devkit_docs.features.documents.models.supersession import ReplacementText, replacement_texts, supersedes_ids
from devkit_docs.features.documents.repositories.index import DocumentIndex


def read_index(root: Path) -> DocumentIndex:
    """Reuse existing cached parses without creating or replacing the workspace memo."""
    return DocumentIndex.load(root, read=lambda path: path.read_text(encoding="utf-8"))


def project_edges(
    index: DocumentIndex,
    view: View,
    nodes: dict[str, Node],
    *,
    files: dict[str, str] | None = None,
) -> Graph:
    """Emit in index order."""
    edges: list[Edge] = []
    for doc in index.documents:
        if doc.path in nodes:
            edges.extend(_edges(index, nodes, doc, files[doc.path] if files is not None else None))
    return Graph(view, tuple(nodes.values()), tuple(edges))


def _fragment_error(document: Document | None, ref: Reference) -> str | None:
    if document is None:
        return None
    if ref.entry is not None:
        if not is_word_led_slug(ref.entry):
            return "invalid"
        count = len(DocumentIndex.entries_named(document, ref.entry))
    elif ref.rule is not None:
        if not is_rule_slug(ref.rule):
            return "invalid"
        count = len(DocumentIndex.rules_named(document, ref.rule))
    else:
        return None
    if not count:
        return "missing"
    return "ambiguous" if count > 1 else None


def _source_rule(document: Document, ref: Reference) -> str | None:
    if ref.field == BODY:
        for rule in document.rules:
            if rule.line <= ref.line <= rule.end_line:
                return rule.slug or None
    return None


def _occurrences(
    index: DocumentIndex, doc: Document, text: str | None
) -> Iterator[tuple[Reference, ReplacementText | None]]:
    for ref in doc.references:
        yield ref, None

    # Only decisions use supersedes for replacements. On a Unit it records provenance.
    value = doc.frontmatter.get("supersedes")
    if not doc.id.startswith(("ADR-", "PADR-")) or not supersedes_ids(value):
        return
    if text is None:
        text = (index.root / doc.path).read_text(encoding="utf-8")
    block = locate(text)
    if block is None or (field := field_node(block.header, "supersedes")) is None:
        return
    node = field[1]
    entries = node.value if isinstance(node, yaml.SequenceNode) else [node]
    values = value if isinstance(value, list) else [value]
    statements: dict[str, ReplacementText] = {}
    for item in replacement_texts(text):
        if not item.pointer:
            statements.setdefault(index.canonical_id(item.id), item)
    for entry, raw in zip(entries, values, strict=True):
        if not isinstance(raw, str):
            continue
        written = raw.strip()
        start, end = entry.start_mark, entry.end_mark
        ref = Reference(
            target=written,
            source=doc.id,
            path=doc.path,
            field="supersedes",
            line=start.line + 2,
            column=start.column + 1,
            start=block.header_start + start.index,
            end=block.header_start + end.index,
        )
        yield ref, statements.get(index.canonical_id(written))


def _is_dependency(doc: Document, ref: Reference, resolved: Document | None) -> bool:
    """Keep an unresolved prerequisite, but never promote a wrong-kind entry or an auxiliary file."""
    if ref.field != "depends_on":
        return False
    kind = kind_of(ref.target)
    if doc.kind is Kind.MILESTONE:
        return kind is Kind.MILESTONE
    return is_unit_anchor(doc) and kind in (Kind.PROPOSAL, Kind.SPEC) and (resolved is None or is_unit_anchor(resolved))


def _edges(index: DocumentIndex, nodes: dict[str, Node], doc: Document, text: str | None) -> Iterator[Edge]:
    for position, (ref, statement) in enumerate(_occurrences(index, doc, text)):
        found = index.canonical(ref.target)
        resolved = found[0] if found else None
        target: Node | Unresolved
        if resolved is None:
            reason = "ambiguous" if index.declares(ref.target) else "missing"
            target = Unresolved(ref.target, reason)
        elif resolved.path not in nodes:
            continue
        else:
            target = nodes[resolved.path]

        relation = "DEPENDS_ON" if _is_dependency(doc, ref, resolved) else "REFERENCES"
        scope = None
        if ref.field == "supersedes":
            relation = "SUPERSEDES"
            whole = (
                resolved is not None
                and resolved.status == "superseded"
                and index.canonical_id(str(resolved.frontmatter.get("superseded_by", ""))) == doc.id
            )
            scope = "whole" if whole else "partial"
        failure = _fragment_error(resolved, ref)
        yield Edge(
            source=nodes[doc.path],
            target=target,
            relation=relation,
            occurrence=f"{doc.path}:{ref.start}:{position}",
            field=ref.field,
            written=ref.target,
            line=ref.line,
            column=ref.column,
            start=ref.start,
            end=ref.entry_end or ref.rule_end or ref.end,
            source_rule=_source_rule(doc, ref),
            fragment=ref.entry if ref.entry is not None else ref.rule,
            entry_error=failure if ref.entry is not None else None,
            rule_error=failure if ref.rule is not None else None,
            scope=scope,
            statement=statement.text if statement else None,
            statement_line=statement.line if statement else None,
            proposed=relation == "SUPERSEDES" and doc.id.startswith("PADR-"),
        )
