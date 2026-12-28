"""Read one document: its identity from the frontmatter, its references from the frontmatter and the prose.

The frontmatter follows devkit's grammar (``devkit_core.core.frontmatter``): a
malformed block raises ``FrontmatterError``. A document is indexed only when
its ``id`` (or, for a reconcile file, ``reconcile_id``) is a well-formed ID;
``id``, ``reconcile_id`` and ``status`` must be strings. Body references are
`` `ID` `` code spans and ``[ID]`` brackets in prose (``markdown.visible_lines``);
a heading line ``# ... ID ...`` does not reference the document's own ID. A
rule citation `` `<document ID>#<fragment>` `` (or in brackets) is a reference to the
capability that keeps its fragment (``ADR-rule-references``), and a capability
document lists its rules (``models.rules``). A rule's marker names
no work item: nothing inside its bracket is a reference, a legacy
``[planned: <ID>]`` included (``ADR-bare-planned-markers``).

``aliases`` declares previous or alternate IDs of the document itself
(``ADR-document-id-aliases``): a list of full IDs with the document's own
prefix, never its own ID, never repeated and never a legacy date- or
number-based form. A malformed item is left out and recorded as an alias issue.

``field_node`` finds the YAML nodes of one top-level frontmatter key, for a reader that needs where a field is
written (``field_nodes`` all of them).
"""

from __future__ import annotations

import re
from typing import Any

import yaml
from devkit_core.core import FrontmatterError, safe_compose
from devkit_core.core.frontmatter import load_header, locate
from devkit_dist.base.docs_layout import grouped_path

from devkit_docs.features.documents.models.ids import CITATION_SOURCE, ID_SOURCE, Kind, is_id, is_legacy_id, kind_of
from devkit_docs.features.documents.models.kinds import definition
from devkit_docs.features.documents.models.markdown import visible_lines
from devkit_docs.features.documents.models.model import (
    ALIASES,
    BODY,
    IDENTITY_FIELDS,
    INVARIANTS,
    LIST_FIELDS,
    PROVENANCE_FIELDS,
    SCALAR_FIELDS,
    Document,
    Issue,
    Reference,
    is_unit_anchor,
)
from devkit_docs.features.documents.models.rules import rules_with_markers

_CODE_SPAN_ID = re.compile(rf"`({ID_SOURCE})`")
_BRACKET_ID = re.compile(rf"\[({ID_SOURCE})\]")
_CODE_SPAN_CITATION = re.compile(rf"`{CITATION_SOURCE}`")
_BRACKET_CITATION = re.compile(rf"\[{CITATION_SOURCE}\]")
_STRING_FIELDS = (*IDENTITY_FIELDS, "status")


class _PinnedDocument(Document):
    """Use current anchor grammar for a previous revision while retaining every source location."""

    __slots__ = ()

    @property
    def layout_path(self) -> str:
        return grouped_path(self.path)


def parse_document(path: str, text: str, *, pinned: bool = False) -> Document | None:
    """The document at workspace-relative ``path``, or ``None`` when it declares no well-formed ID.

    Raises ``FrontmatterError`` for a malformed frontmatter block or a non-string ``id``, ``reconcile_id`` or
    ``status``.
    """
    block = locate(text)
    if block is None:
        return None
    header_line = text.count("\n", 0, block.header_start) + 1
    data = load_header(block.header, line_offset=header_line - 1, source=path)
    for name in _STRING_FIELDS:
        if name in data and not isinstance(data[name], str):
            raise FrontmatterError(f"{path}: frontmatter {name} must be a string", target_files=[path])
    document_id = next((data[name] for name in IDENTITY_FIELDS if data.get(name)), "")
    kind = kind_of(document_id)
    if kind is None:
        return None
    document_type = _PinnedDocument if pinned else Document
    document = document_type(id=document_id, path=path, kind=kind, frontmatter=data)
    fields = [name for name in (*LIST_FIELDS, *SCALAR_FIELDS, *PROVENANCE_FIELDS) if name in data]
    nodes = field_nodes(block.header) if fields or ALIASES in data or "milestone" in data else {}
    line_starts = _line_starts(text) if fields or ALIASES in data else []
    if ALIASES in data:
        _aliases(document, data[ALIASES], _value(nodes.get(ALIASES)), line_starts, header_line)
    if "milestone" in data and not pinned:
        # A retained proposal may still carry placement evidence from before the field was retired.
        line = header_line + (nodes["milestone"][0].start_mark.line if "milestone" in nodes else 0)
        document.issues.append(
            Issue(line, "milestone is obsolete. List proposal IDs in the milestone's proposals field")
        )
    for name in fields:
        if name in {"decomposed_from", "supersedes"} and not is_unit_anchor(document):
            continue
        if name == "depends_on" and document.kind is not Kind.MILESTONE and not is_unit_anchor(document):
            document.issues.append(
                Issue(header_line, "depends_on is valid only on milestones and proposal/spec anchors")
            )
            continue
        if name == INVARIANTS and document.kind is not Kind.CAPABILITY:
            document.issues.append(Issue(header_line, "invariants is valid only on capabilities"))
            continue
        if name == "proposals" and document.kind is not Kind.MILESTONE:
            line = header_line + (nodes[name][0].start_mark.line if name in nodes else 0)
            document.issues.append(Issue(line, "proposals is valid only on milestones"))
            continue
        refs = _field_references(document, name, data[name], _value(nodes.get(name)), line_starts, header_line)
        if name == "proposals":
            seen: set[str] = set()
            for ref in refs:
                if ref.target in seen:
                    document.issues.append(Issue(ref.line, f"proposals repeats target {ref.target}"))
                seen.add(ref.target)
        (document.provenance if name in PROVENANCE_FIELDS else document.references).extend(refs)
    body = body_references(text, path=document.path, source_id=document.id, start=block.end, first_line=block.body_line)
    if definition(kind).rules:
        document.rules, spans = rules_with_markers(text, start=block.end, first_line=block.body_line)
        if spans:
            body = [ref for ref in body if not any(span.start <= ref.start < span.end for span in spans)]
    document.references.extend(body)
    return document


def _line_starts(text: str) -> list[int]:
    """The offset of the first character of each line (index 0 is line 1)."""
    starts = [0]
    index = text.find("\n")
    while index >= 0:
        starts.append(index + 1)
        index = text.find("\n", index + 1)
    return starts


type FieldNode = tuple[yaml.ScalarNode, yaml.Node]


def field_nodes(header: str, *, source: str = "document frontmatter") -> dict[str, FieldNode]:
    """The key and value nodes of each top-level scalar key of the frontmatter ``header``, the first occurrence of a
    repeated key; empty when the header holds no mapping. Raises ``yaml.YAMLError`` when it does not compose."""
    root = safe_compose(header, source=source)
    if not isinstance(root, yaml.MappingNode):
        return {}
    found: dict[str, FieldNode] = {}
    for key, value in root.value:
        if isinstance(key, yaml.ScalarNode):
            found.setdefault(key.value, (key, value))
    return found


def field_node(header: str, name: str, *, source: str = "document frontmatter") -> FieldNode | None:
    """The key and value nodes of the top-level frontmatter key ``name`` (``field_nodes``); ``None`` when absent or
    when the header holds no mapping. Raises ``yaml.YAMLError`` when the header does not compose."""
    return field_nodes(header, source=source).get(name)


def _value(found: FieldNode | None) -> yaml.Node | None:
    return found[1] if found is not None else None


def _field_references(
    document: Document, name: str, value: Any, node: yaml.Node | None, line_starts: list[int], header_line: int
) -> list[Reference]:
    line = header_line + (node.start_mark.line if node is not None else 0)
    if name in LIST_FIELDS:
        if not isinstance(value, list) or not isinstance(node, yaml.SequenceNode):
            document.issues.append(Issue(line, f"{name} must be a list of IDs"))
            return []
        items = list(zip(value, node.value, strict=True))
    else:
        if not isinstance(value, str) or not isinstance(node, yaml.ScalarNode):
            document.issues.append(Issue(line, f"{name} must be one ID"))
            return []
        items = [(value, node)]
    refs = []
    for item, item_node in items:
        start, end = item_node.start_mark, item_node.end_mark
        if not isinstance(item, str):
            document.issues.append(Issue(header_line + start.line, f"{name} must contain string IDs"))
            continue
        refs.append(
            Reference(
                target=item,
                source=document.id,
                path=document.path,
                field=name,
                line=header_line + start.line,
                column=start.column + 1,
                start=line_starts[header_line + start.line - 1] + start.column,
                end=line_starts[header_line + end.line - 1] + end.column,
            )
        )
    return refs


def _aliases(document: Document, value: Any, node: yaml.Node | None, line_starts: list[int], header_line: int) -> None:
    """Keep the well-formed ``aliases`` items of ``document`` and record an issue for each malformed one."""
    line = header_line + (node.start_mark.line if node is not None else 0)
    if not isinstance(value, list) or not isinstance(node, yaml.SequenceNode):
        document.alias_issues.append(Issue(line, "aliases must be a list of IDs"))
        return
    prefix = document.id.split("-", 1)[0] + "-"
    kept: list[str] = []
    spans: list[tuple[int, int]] = []
    for item, item_node in zip(value, node.value, strict=True):
        item_line = header_line + item_node.start_mark.line
        if not isinstance(item, str):
            document.alias_issues.append(Issue(item_line, "aliases must contain string IDs"))
            continue
        problem = _alias_problem(document.id, prefix, item, kept)
        if problem is not None:
            document.alias_issues.append(Issue(item_line, problem))
            continue
        start, end = item_node.start_mark, item_node.end_mark
        kept.append(item)
        spans.append(
            (
                line_starts[header_line + start.line - 1] + start.column,
                line_starts[header_line + end.line - 1] + end.column,
            )
        )
    document.aliases = tuple(kept)
    document.alias_spans = tuple(spans)


def _alias_problem(document_id: str, prefix: str, item: str, kept: list[str]) -> str | None:
    if not is_id(item):
        return f"aliases must contain full document IDs, got {item!r}"
    if is_legacy_id(item):
        return f"alias {item} has a date- or number-based form; use a slug ID"
    if not item.startswith(prefix):
        return f"alias {item} must have the document's own prefix {prefix}"
    if item == document_id:
        return f"alias {item} is the document's own ID"
    if item in kept:
        return f"alias {item} is repeated"
    return None


# [SHARED: body_references topic=documents summary="List the document and rule IDs that prose cites, with offsets"]
# [USE_WHEN: "finding or rewriting the IDs that a document body cites"]
# [NOT_WHEN: "reading references from frontmatter fields"]
def body_references(
    text: str, *, path: str, source_id: str | None = None, start: int = 0, first_line: int = 1
) -> list[Reference]:
    """The prose references of ``text[start:]`` (a document body, its first line numbered ``first_line``) at ``path``.

    `` `ID` `` code spans and ``[ID]`` brackets in prose (``markdown.visible_lines``), and rule citations in either
    form, in reading order, with offsets into ``text``. ``source_id`` is the referring document's ID (``""`` in each reference without one, as for a README
    or a material without frontmatter); only when it is given does a heading line ``# ... ID ...`` skip that ID.
    """
    refs: list[Reference] = []
    for line in visible_lines(text, start=start, first_line=first_line):
        heading = source_id is not None and line.text.lstrip().startswith("# ")
        found = [(match, False) for match in _CODE_SPAN_ID.finditer(line.text)]
        found += [(match, True) for match in _BRACKET_ID.finditer(line.text)]
        found += [(match, False) for match in _CODE_SPAN_CITATION.finditer(line.text)]
        found += [(match, True) for match in _BRACKET_CITATION.finditer(line.text)]
        for match, bracket in sorted(found, key=lambda item: item[0].start()):
            target = match.group(1)
            cited = match.lastindex == 2
            if heading and target == source_id and not cited:
                continue
            refs.append(
                Reference(
                    target=target,
                    source=source_id or "",
                    path=path,
                    field=BODY,
                    line=line.number,
                    column=match.start(1) + 1,
                    start=line.offset + match.start(1),
                    end=line.offset + match.end(1),
                    bracket=bracket,
                    rule=match.group(2) if cited else None,
                    rule_end=line.offset + match.end(2) if cited else None,
                )
            )
    return refs
