"""The rules of a capability document body (``ADR-capability-rule-ids``).

A rule is a list item that starts at column 0 with ``<number>. `` and whose text opens with a bold span, in any
section. Bullets, indented (nested) items and numbered items without a leading bold span are not rules; a nested item
belongs to the rule that contains it. Lines the shared scanner classifies as fenced or indented code or as an HTML
comment never open a rule.

A rule's extent runs from its item line to where its list item ends: before the next column-0 list item or heading
(prose lines only, so fenced code never ends it), before the first non-blank line that follows a blank line and is
neither indented nor a list item, or at the end of the body. Its ``end_line`` is the last non-blank line of that
extent. IDs are computed on every parse; no anchor stores them.

A rule's marker (``ADR-rule-markers``) is read from its item line as the prose scanner masks it
(``markdown.visible_lines``), right after the closing ``**`` of the bold span: one ``:`` or none, whitespace, then
``[planned``, ``[partial`` or ``[review`` with the keyword followed by ``]``, ``:`` or whitespace. ``[planned: <ID>]``
with exactly one document ID and a bare ``[partial]`` or ``[review]`` are valid (``ADR-review-rule-status``); any
other bracket opening with a keyword there (no ID, several IDs, a wrong separator, an argument on ``partial`` or
``review``, no closing ``]``) is still a marker of that keyword, malformed and without work. A bracket followed by ``:`` is a link label the scanner masks, so it is never a marker. Only the first
bracket counts; the slug comes from the bold span alone.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, replace

from devkit_agt.features.rules.models.markdown import LineKind, scan

from devkit_docs.features.documents.models.ids import ID_SOURCE, rule_slug
from devkit_docs.features.documents.models.markdown import visible_lines
from devkit_docs.features.documents.models.model import Rule

_RULE_ITEM = re.compile(r"^[0-9]+\. +\*\*(.+?)\*\*")
_LIST_ITEM = re.compile(r"^(?:[-*+]|[0-9]{1,9}[.)])(?:[ \t]|$)")
_HEADING = re.compile(r"^#{1,6}(?:[ \t]|$)")
# The kinds whose column-0 line after a blank line ends a list item; code block content never does.
_ENDING_KINDS = (LineKind.PROSE, LineKind.FENCE, LineKind.COMMENT)
PLANNED = "planned"
PARTIAL = "partial"
REVIEW = "review"
_BARE = (PARTIAL, REVIEW)
"""The keywords whose valid marker is the bare bracket; an argument makes it malformed."""
_MARKER = re.compile(r"(?::)?[ \t]+\[(planned|partial|review)(?=[\]: \t])")
_PLANNED_WORK = re.compile(rf":[ \t]*({ID_SOURCE})[ \t]*")


@dataclass(frozen=True, slots=True)
class MarkerSpan:
    """Where a valid ``planned`` marker's work ID is written: its 1-based ``line`` and ``column`` and its ``start`` and
    ``end`` character offsets in the document text."""

    work: str
    line: int
    column: int
    start: int
    end: int


def capability_rules(text: str, *, start: int = 0, first_line: int = 1) -> tuple[Rule, ...]:
    """The rules of the body ``text[start:]`` (its first line numbered ``first_line``), in document order."""
    return rules_with_markers(text, start=start, first_line=first_line)[0]


def rules_with_markers(
    text: str, *, start: int = 0, first_line: int = 1
) -> tuple[tuple[Rule, ...], tuple[MarkerSpan, ...]]:
    """The rules of the body ``text[start:]`` with their markers, and the span of each valid ``planned`` work ID."""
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
                current, column = _marked(Rule(rule_slug(name), name, last, last), masked.get(last, ""), match.end())
                if current.work is not None and column is not None:
                    offset = scanned.offset + column
                    spans.append(MarkerSpan(current.work, last, column + 1, offset, offset + len(current.work)))
    if current is not None:
        rules.append(replace(current, end_line=last))
    return tuple(rules), tuple(spans)


def _marked(rule: Rule, masked: str, after: int) -> tuple[Rule, int | None]:
    """``rule`` with the marker its masked item line ``masked`` holds right after offset ``after`` (the bold span),
    and the 0-based column of a valid ``planned`` marker's work ID."""
    found = _MARKER.match(masked, after)
    if found is None:
        return rule, None
    keyword, opened = found.group(1), found.end()
    close = masked.find("]", opened)
    if close >= 0 and masked.startswith(":", close + 1):
        return rule, None  # a link label; the scanner masks it already
    if close < 0:
        return replace(rule, marker=keyword, malformed=True), None
    if keyword in _BARE:
        return replace(rule, marker=keyword, malformed=bool(masked[opened:close].strip())), None
    work = _PLANNED_WORK.fullmatch(masked, opened, close)
    if work is None:
        return replace(rule, marker=PLANNED, malformed=True), None
    return replace(rule, marker=PLANNED, work=work.group(1)), work.start(1)
