"""``RULE-traceability-link``: use cases and capabilities link each other in both directions.

A use case (a document under ``docs/behavior/usecases/``) lists the capabilities it needs in ``capabilities``; a capability
(under ``docs/behavior/capabilities/``) lists the use cases it serves in ``usecases``. The relation is M:N and must be recorded
on both sides by exact ID: when a use case lists a capability that does not list the use case back, or a capability
lists a use case that does not list it back, the document missing the reverse link is reported. When that document
is not reported (the run does not target it), the one-sided link is reported on the referencing document instead, so
a change that adds only one side is caught.

The fix appends the missing ID to the reverse field (creating the field when absent, keeping a flow ``[...]`` or
block list in its style), in current documents only and within the targets when the run names any. It never guesses:
a link is fixed only when both IDs are declared by exactly one document and the field is absent or a list. Missing
targets, duplicate IDs and wrong ID kinds are ``RULE-document-reference``'s. A link with a retired end
(``status: retired``, trimmed and case-insensitive) needs no reverse link and is neither reported nor fixed
(``ADR-living-spec-lifecycle-status``).

Links resolve through ``DocumentIndex.canonical``: a link written with an alias of the other document counts as a
link to it, in both directions, so the fix never adds the canonical ID beside an alias (``RULE-document-reference``
rewrites the alias).

Use cases and capabilities of a namespace docs root (``docs/packages/<name>/behavior/usecases/``, ``.../capabilities/``)
are checked as the global ones, and links cross namespaces freely: IDs are repository-wide. A document in a docs
root's archive (``<root>/_archive/usecases/``, ``.../capabilities/``) is judged by its logical path, as in place.
"""

from __future__ import annotations

from dataclasses import dataclass

import yaml
from devkit_agt.features.rules import Phase, RuleContext, Severity, Violation
from devkit_agt.features.rules.services.builtins import BaseRule
from devkit_core.core import FrontmatterError
from devkit_core.core.frontmatter import load_header, locate

from devkit_docs.features.documents import (
    RETIRED,
    Document,
    DocumentIndex,
    Kind,
    Reference,
    definition,
    field_node,
    living_status,
)
from devkit_docs.features.documents.models.namespace import Namespace
from devkit_docs.features.documents.services.namespaces import living_path
from devkit_docs.features.governance import FIX_COMMAND, document_index, is_material, namespaces, reportable
from devkit_docs.features.governance.services.documents import require_layout

RULE_ID = "RULE-traceability-link"
# The pair of kinds this rule links (their directories come from the kind table), and the field of each side that
# holds the IDs of the other side.
USECASE_FIELD = "capabilities"
CAPABILITY_FIELD = "usecases"


@dataclass(frozen=True, slots=True)
class _Gap:
    """``source`` links ``target`` through ``ref``, but ``target``'s ``field`` does not list ``source``."""

    source: Document
    target: Document
    ref: Reference
    field: str
    label: str  # what ``target`` is missing: "use case" or "capability"

    def fixable(self, index: DocumentIndex) -> bool:
        """Whether the fix adds the link: both IDs are unambiguous and ``field`` is absent or a list."""
        unique = all(len(index.by_id.get(d.id, [])) == 1 for d in (self.source, self.target))
        return unique and isinstance(self.target.frontmatter.get(self.field, []), list)


def _links(document: Document, field: str) -> list[Reference]:
    return [ref for ref in document.references if ref.field == field]


def _lists(index: DocumentIndex, document: Document, field: str, document_id: str) -> bool:
    return any(index.canonical_id(ref.target.strip()) == document_id for ref in _links(document, field))


def _retired(document: Document) -> bool:
    return living_status(document.frontmatter.get("status")) == RETIRED


def _gaps(index: DocumentIndex, registered: tuple[Namespace, ...]) -> list[_Gap]:
    """Every one-sided link, use cases before capabilities, each reported once per target document."""
    current = [(d, living_path(d.path, namespaces=registered)) for d in index.documents if not is_material(d)]
    usecases_directory = f"docs/{definition(Kind.USECASE).grouped_directory}/"
    capabilities_directory = f"docs/{definition(Kind.CAPABILITY).grouped_directory}/"
    usecases = [d for d, path in current if path.startswith(usecases_directory)]
    capabilities = [d for d, path in current if path.startswith(capabilities_directory)]
    gaps: list[_Gap] = []
    seen: set[tuple[str, str]] = set()
    for sources, targets, field, back, label in (
        (usecases, capabilities, USECASE_FIELD, CAPABILITY_FIELD, "use case"),
        (capabilities, usecases, CAPABILITY_FIELD, USECASE_FIELD, "capability"),
    ):
        by_id: dict[str, list[Document]] = {}
        for target in targets:
            by_id.setdefault(target.id, []).append(target)
        for source in sources:
            for ref in _links(source, field):
                for target in by_id.get(index.canonical_id(ref.target.strip()), []):
                    key = (source.path, target.path)
                    if _retired(source) or _retired(target):
                        continue  # a link with a retired end needs no reverse link (CAP-GOV-spec-rules 3.6 rule 1)
                    if key not in seen and not _lists(index, target, back, source.id):
                        seen.add(key)
                        gaps.append(_Gap(source, target, ref, back, label))
    return gaps


class TraceabilityLinkRule(BaseRule):
    def __init__(self) -> None:
        super().__init__(
            id=RULE_ID,
            name="bidirectional-traceability-link-check",
            description="Use cases and capabilities record their M:N links in both directions by exact ID.",
            phase=Phase.LINTER,
            severity=Severity.ERROR,
            guide="guide.md",
            related=("docs:living-spec-writing",),
        )

    def check(self, ctx: RuleContext) -> list[Violation]:
        index = document_index(ctx)
        found: list[Violation] = []
        for gap in _gaps(index, namespaces(ctx)):
            source, target = gap.source, gap.target
            fixable = gap.fixable(index)
            if reportable(ctx, index, target):
                remediation = f"Add {source.id} to the {gap.field} list of {target.path}"
                found.append(
                    Violation(
                        rule_id=self.id,
                        file=target.path,
                        line=1,
                        message=f"{target.id} is missing the reverse {gap.label} link to {source.id} ({source.path})",
                        remediation=f"{remediation}, or run `{FIX_COMMAND}`" if fixable else remediation,
                        fixable=fixable,
                    )
                )
            elif reportable(ctx, index, source):
                found.append(
                    Violation(
                        rule_id=self.id,
                        file=source.path,
                        line=gap.ref.line,
                        column=gap.ref.column,
                        message=f"{source.id} links {target.id}, but {target.path} does not list {source.id}"
                        f" in {gap.field}",
                        remediation=f"Add {source.id} to the {gap.field} list of {target.path}"
                        + (f", or run `{FIX_COMMAND} {target.path}`" if fixable else ""),
                    )
                )
        return found

    def fix(self, ctx: RuleContext) -> list[str]:
        require_layout(ctx)
        index = document_index(ctx)
        additions: dict[str, dict[str, list[str]]] = {}
        for gap in _gaps(index, namespaces(ctx)):
            target = gap.target
            if index.is_historical(target) or not ctx.is_file_targeted(target.path) or not gap.fixable(index):
                continue
            items = additions.setdefault(target.path, {}).setdefault(gap.field, [])
            if gap.source.id not in items:
                items.append(gap.source.id)
        changed: list[str] = []
        for path, fields in additions.items():
            text = ctx.cache.read_text_strict(path)
            if text is None:
                continue
            updated: str | None = text
            for field, ids in fields.items():
                updated = _add_items(updated, field, ids) if updated is not None else None
            if updated is not None and updated != text:
                ctx.cache.write_text(path, updated, dry_run=ctx.dry_run)
                changed.append(path)
        return changed


def _add_items(text: str, field: str, ids: list[str]) -> str | None:
    """Append IDs only when reparsing confirms that no other field changed."""
    try:
        block = locate(text)
        if block is None:
            return None
        original = load_header(block.header, source="frontmatter fixer")
        items = original.get(field, [])
        if not isinstance(items, list):
            return None
        updated = _append_items(text, field, ids)
        if updated is None:
            return None
        replacement = locate(updated)
        if replacement is None:
            return None
        expected = original | {field: [*items, *ids]}
        if load_header(replacement.header, source="frontmatter fixer") != expected:
            return None
    except (FrontmatterError, RecursionError):
        return None
    return updated


def _append_items(text: str, field: str, ids: list[str]) -> str | None:
    """``text`` with ``ids`` appended to the frontmatter list ``field``; ``None`` when that is not safe.

    An absent field is added at the end of the header as a block list; a flow list (``[]``, ``[A]``) gets the IDs
    inside its brackets and a block list new ``- ID`` lines at its indentation. Any other value is left alone.
    """
    try:
        block = locate(text)
    except FrontmatterError:
        return None
    if block is None:
        return None
    newline = block.newline or "\n"
    try:
        found = field_node(block.header, field, source="frontmatter fixer")
    except yaml.YAMLError:
        return None
    node = found[1] if found is not None else None
    if node is None:
        entry = f"{field}:{newline}" + "".join(f"  - {item}{newline}" for item in ids)
        return text[: block.header_end] + entry + text[block.header_end :]
    if not isinstance(node, yaml.SequenceNode):
        return None
    starts = [0] + [i + 1 for i, char in enumerate(block.header) if char == "\n"]

    def offset(mark: yaml.Mark) -> int:
        return block.header_start + starts[mark.line] + mark.column

    if node.flow_style:
        if node.value:
            at = offset(node.value[-1].end_mark)
            return text[:at] + "".join(f", {item}" for item in ids) + text[at:]
        at = text.rindex("]", 0, offset(node.end_mark))
        return text[:at] + ", ".join(ids) + text[at:]
    if not node.value:
        return None
    # A block scalar ends at the next line's start, unlike a plain or quoted
    # scalar. The sequence's end mark is the insertion boundary in both cases.
    end = block.header_start + node.end_mark.index
    indent = " " * node.start_mark.column
    entries = "".join(f"{indent}- {item}{newline}" for item in ids)
    return text[:end] + entries + text[end:]
