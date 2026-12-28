"""Check untouched incoming references against selected, exact declaration changes."""

from __future__ import annotations

from collections.abc import Iterator

from devkit_agt.features.rules import ChangeSpan, FileChange, Phase, RuleContext, Severity, Violation
from devkit_agt.features.rules.services.builtins import BaseRule
from devkit_core.core import FrontmatterError
from devkit_core.core.frontmatter import locate

from devkit_docs.features.documents import Document, DocumentIndex, Kind, field_nodes, is_document_path, parse_document
from devkit_docs.features.documents.models.model import IDENTITY_FIELDS
from devkit_docs.features.governance import document_index
from devkit_docs.features.governance.services.documents import is_reserved_knowledge_path
from devkit_docs.features.governance.usecases.document_reference import DocumentReferenceRule


def _header_spans(change: FileChange, document: Document) -> dict[str, ChangeSpan]:
    """Use YAML positions so a removed alias in a block list points to its own item."""
    block = locate(change.before)
    if block is None:
        return {}
    first = change.before.count("\n", 0, block.header_start) + 1
    fields = field_nodes(block.header)
    spans = {"header": change.span("before", 1, block.body_line)}
    if "aliases" in fields:
        line = first + fields["aliases"][0].start_mark.line
        spans["aliases"] = change.span("before", line, line + 1)
    for name in (*IDENTITY_FIELDS, "type"):
        if name in fields:
            key, value = fields[name]
            identity = "type" if name == "type" else document.id
            if name == "type" or document.frontmatter.get(name) == document.id:
                spans[identity] = change.span("before", first + key.start_mark.line, first + value.end_mark.line + 1)
    for alias, (start, end) in zip(document.aliases, document.alias_spans, strict=True):
        line = change.before.count("\n", 0, start) + 1
        spans[alias] = change.span("before", line, line + change.before.count("\n", start, end) + 1)
    return spans


def _lost_addresses(
    change: FileChange, document: Document, before: DocumentIndex, current: DocumentIndex
) -> Iterator[tuple[str, ChangeSpan]]:
    """A document or key that still resolves anywhere in the current index survives a move."""
    spans = _header_spans(change, document)
    for name in (document.id, *document.aliases):
        previous = before.canonical(name)
        if previous is None or previous[0] is not document:
            continue
        resolved = current.canonical(name)
        identity = spans.get(name)
        aliases = spans.get("aliases") if name != document.id else None
        declaration = (identity, aliases, spans.get(document.id))
        if resolved is None:
            for span in (*declaration, spans.get("header")):
                if span is not None and change.affects(span):
                    yield name, span
                    break
        for entry in document.entries:
            key = entry.key
            if key is None or not entry.valid or len(before.entries_named(document, key)) != 1:
                continue
            if resolved and len(current.entries_named(resolved[0], key)) == 1:
                continue
            # A key can disappear with its heading, the written ID or alias, or the glossary type.
            heading = change.span("before", entry.line, entry.line + 1)
            # A changed fence or comment can hide an unchanged heading. Include the
            # nearest changed context preceding the declaration in that case.
            start = max((h.before.start for h in change.hunks if h.before.start < entry.line), default=entry.line)
            context = change.span("before", start, entry.line + 1)
            for span in (heading, *declaration, spans.get("type"), context, spans.get("header")):
                if span is not None and change.affects(span):
                    yield f"{name}#{key}", span
                    break


def _losses(ctx: RuleContext, index: DocumentIndex) -> dict[str, ChangeSpan]:
    """Overlay selected before texts on the run's existing declarations, without reading another tree."""
    changed = {
        path: change
        for path, change in ctx.changes.items()
        if change.available and change.hunks and is_document_path(path) and not is_reserved_knowledge_path(path)
    }
    prior: list[Document] = []
    for path, change in changed.items():
        try:
            document = parse_document(path, change.before)
        except FrontmatterError:
            continue
        if document is not None and document.kind in (Kind.KNOWLEDGE, Kind.MATERIAL):
            prior.append(document)
    if not prior:
        return {}
    before = DocumentIndex(index.root)
    for document in index.documents:
        if document.path not in changed and document.kind in (Kind.KNOWLEDGE, Kind.MATERIAL):
            before.add(document)
    for document in prior:
        before.add(document)
    return {
        address: span
        for document in prior
        for address, span in _lost_addresses(changed[document.path], document, before, index)
    }


class KnowledgeReferenceChangeRule(BaseRule):
    def __init__(self) -> None:
        super().__init__(
            id="RULE-knowledge-reference-change",
            name="knowledge-reference-change",
            description="Keep current citations resolvable when removing knowledge or material identities.",
            phase=Phase.LINTER,
            severity=Severity.ERROR,
            change_scope=True,
            guide="guide.md",
            related=("docs:living-spec-writing",),
        )

    def check(self, ctx: RuleContext) -> list[Violation]:
        if not ctx.change_available or not ctx.changes:
            return []
        index = document_index(ctx)
        lost = _losses(ctx, index)
        if not lost:
            return []
        found = []
        for path, line, address in DocumentReferenceRule().knowledge_citations(ctx, index, set(lost)):
            span = lost[address]
            found.append(
                Violation(
                    rule_id=self.id,
                    file=span.path,
                    line=span.start,
                    message=f"Removing {address} breaks the citation at {path}:{line}",
                    remediation="Restore the declaration or update the citation in the same change",
                    change_span=span,
                )
            )
        return found
