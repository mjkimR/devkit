"""The rules of a capability document body (``ADR-capability-rule-ids``).

A rule is a list item that starts at column 0 with ``<number>. `` and whose text opens with a bold span, in any
section. Bullets, indented (nested) items and numbered items without a leading bold span are not rules; a nested item
belongs to the rule that contains it. Lines the shared scanner classifies as fenced or indented code or as an HTML
comment never open a rule.

A rule's extent runs from its item line to where its list item ends: before the next column-0 list item or heading
(prose lines only, so fenced code never ends it), before the first non-blank line that follows a blank line and is
neither indented nor a list item, or at the end of the body. Its ``end_line`` is the last non-blank line of that
extent. IDs are computed on every parse; no anchor stores them.
"""

from __future__ import annotations

import re

from devkit_agt.features.rules.models.markdown import LineKind, scan

from devkit_docs.features.documents.models.ids import rule_slug
from devkit_docs.features.documents.models.model import Rule

_RULE_ITEM = re.compile(r"^[0-9]+\. +\*\*(.+?)\*\*")
_LIST_ITEM = re.compile(r"^(?:[-*+]|[0-9]{1,9}[.)])(?:[ \t]|$)")
_HEADING = re.compile(r"^#{1,6}(?:[ \t]|$)")
# The kinds whose column-0 line after a blank line ends a list item; code block content never does.
_ENDING_KINDS = (LineKind.PROSE, LineKind.FENCE, LineKind.COMMENT)


def capability_rules(text: str, *, start: int = 0, first_line: int = 1) -> tuple[Rule, ...]:
    """The rules of the body ``text[start:]`` (its first line numbered ``first_line``), in document order."""
    rules: list[Rule] = []
    name: str | None = None
    line = last = 0
    after_blank = False
    for scanned in scan(text, start=start, first_line=first_line):
        content = scanned.line.removesuffix("\r")
        if not content.strip():
            after_blank = True
            continue
        prose = scanned.kind is LineKind.PROSE
        if name is not None:
            listed = _LIST_ITEM.match(content) is not None
            column0 = not content[0].isspace()
            if (prose and (listed or _HEADING.match(content))) or (
                after_blank and column0 and not listed and scanned.kind in _ENDING_KINDS
            ):
                rules.append(Rule(rule_slug(name), name, line, last))
                name = None
            else:
                last = scanned.number
        after_blank = False
        if prose and name is None:
            match = _RULE_ITEM.match(scanned.text)
            if match is not None:
                name, line, last = match.group(1), scanned.number, scanned.number
    if name is not None:
        rules.append(Rule(rule_slug(name), name, line, last))
    return tuple(rules)
