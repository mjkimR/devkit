"""The rules of a capability document body (``ADR-capability-rule-ids``).

A rule is a list item that starts at column 0 with ``<number>. `` and whose text opens with a bold span, in any
section. Bullets, indented (nested) items and numbered items without a leading bold span are not rules; a nested item
belongs to the rule that contains it. Lines the shared scanner classifies as fenced or indented code or as an HTML
comment never open a rule.

An explicit ID (``ADR-explicit-rule-ids``) is a ``{#<id>}`` suffix right after the closing ``**`` of the bold span,
optionally after spaces or tabs, as the prose scanner masks the item line; ``Rule.declared`` keeps its text and the
slug follows ``ids.effective_rule_slug``. A ``{#...}`` anywhere else on the line (after a colon, in a code span) is
rule text.

A rule's extent runs from its item line to where its list item ends: before the next column-0 list item or heading
(prose lines only, so fenced code never ends it), before the first non-blank line that follows a blank line and is
neither indented nor a list item, or at the end of the body. Its ``end_line`` is the last non-blank line of that
extent. IDs are computed on every parse; apart from a rule's own explicit ID suffix, no anchor stores them.

A rule's marker (``ADR-bare-planned-markers``) is read from its item line as the prose scanner masks it
(``markdown.visible_lines``), right after the closing ``**`` of the bold span and its explicit ID, if any: one ``:`` or none, whitespace, then
``[planned`` or ``[partial`` with the keyword followed by ``]``, ``:`` or whitespace. Only a bare ``[planned]`` or
``[partial]`` is valid; any other bracket opening with a keyword there (an argument, a legacy ``[planned: <ID>]``
included, a wrong separator, no closing ``]``) is still a marker of that keyword, malformed. A marker names no work
item, and the text inside its bracket yields no reference: ``marker_spans`` gives each marker's offsets so the parser
drops what the prose scanner found there. A bracket opening with any other word, the retired ``[review]`` included
(``ADR-opt-in-contract-links``), is rule text. A bracket followed by ``:`` is a link label the scanner masks, so it is
never a marker. Only the first bracket counts; the slug comes from the bold span and the explicit ID alone.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, replace

from devkit_agt.features.rules.models.markdown import LineKind, scan

from devkit_docs.features.documents.models.ids import effective_rule_slug
from devkit_docs.features.documents.models.markdown import visible_lines
from devkit_docs.features.documents.models.model import Rule

_RULE_ITEM = re.compile(r"^[0-9]+\. +\*\*(.+?)\*\*")
_LIST_ITEM = re.compile(r"^(?:[-*+]|[0-9]{1,9}[.)])(?:[ \t]|$)")
_HEADING = re.compile(r"^#{1,6}(?:[ \t]|$)")
# The kinds whose column-0 line after a blank line ends a list item; code block content never does.
_ENDING_KINDS = (LineKind.PROSE, LineKind.FENCE, LineKind.COMMENT)
PLANNED = "planned"
PARTIAL = "partial"
_MARKER = re.compile(r"(?::)?[ \t]+\[(planned|partial)(?=[\]: \t])")
_EXPLICIT_ID = re.compile(r"[ \t]*\{#([^}\n]*)\}")


@dataclass(frozen=True, slots=True)
class MarkerSpan:
    """Where a marker's bracket is written: its ``start`` and ``end`` character offsets in the document text, from
    the ``[`` to after the closing ``]`` (or to the end of the item line when it has none)."""

    start: int
    end: int


def rules_with_markers(
    text: str, *, start: int = 0, first_line: int = 1
) -> tuple[tuple[Rule, ...], tuple[MarkerSpan, ...]]:
    """The rules of the body ``text[start:]`` with their markers, and the bracket span of each marker."""
    rules: list[Rule] = []
    spans: list[MarkerSpan] = []
    masked: dict[int, str] | None = None
    current: Rule | None = None
    last = 0
    after_blank = False
    for scanned in scan(text, start=start, first_line=first_line):
        content = scanned.line.removesuffix("\r")
        if not content.strip():
            after_blank = True
            continue
        prose = scanned.kind is LineKind.PROSE
        if current is not None:
            listed = _LIST_ITEM.match(content) is not None
            column0 = not content[0].isspace()
            if (prose and (listed or _HEADING.match(content))) or (
                after_blank and column0 and not listed and scanned.kind in _ENDING_KINDS
            ):
                rules.append(replace(current, end_line=last))
                current = None
            else:
                last = scanned.number
        after_blank = False
        if prose and current is None:
            match = _RULE_ITEM.match(scanned.text)
            if match is not None:
                name, last = match.group(1), scanned.number
                if masked is None:
                    masked = {v.number: v.text for v in visible_lines(text, start=start, first_line=first_line)}
                line = masked.get(last, "")
                explicit = _EXPLICIT_ID.match(line, match.end())
                declared = explicit.group(1) if explicit is not None else None
                rule = Rule(effective_rule_slug(name, declared), name, last, last, declared=declared)
                current, bracket = _marked(rule, line, explicit.end() if explicit is not None else match.end())
                if bracket is not None:
                    spans.append(MarkerSpan(scanned.offset + bracket[0], scanned.offset + bracket[1]))
    if current is not None:
        rules.append(replace(current, end_line=last))
    return tuple(rules), tuple(spans)


def _marked(rule: Rule, masked: str, after: int) -> tuple[Rule, tuple[int, int] | None]:
    """``rule`` with the marker its masked item line ``masked`` holds right after offset ``after`` (the bold span and
    its explicit ID), and the 0-based columns of the marker's bracket (``[`` to after ``]``, or to the line end
    without one)."""
    found = _MARKER.match(masked, after)
    if found is None:
        return rule, None
    keyword, opened = found.group(1), found.end()
    bracket = opened - len(keyword) - 1
    close = masked.find("]", opened)
    if close >= 0 and masked.startswith(":", close + 1):
        return rule, None  # a link label; the scanner masks it already
    if close < 0:
        return replace(rule, marker=keyword, malformed=True), (bracket, len(masked))
    return replace(rule, marker=keyword, malformed=bool(masked[opened:close].strip())), (bracket, close + 1)
