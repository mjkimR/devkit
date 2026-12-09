"""Decision outcome traces: the restating document or rule each Decision Outcome item of a decision names after ``→``
(``CAP-DOCS-document-model`` section 3.1, Decision outcome traces).

``outcome_traces(text)`` reads the list items of the decision's ``Decision Outcome`` section (the heading text, any
level, an optional section number before it) as the shared scanner classifies its prose lines, so fenced code,
indented code and HTML comments never yield a trace. Each item, its continuation lines joined, is one clause; each
``→`` in it opens a trace that runs to the next ``→`` or the item's end. A trace holds one or more targets, read
tolerantly from the five shapes decisions use:

- a backticked rule citation `` `CAP-X-y#slug` ``;
- an ID, backticked or plain, followed by one or more backticked fragments `` `#slug` ``;
- an ID followed by quoted rule titles: ``rule "<title>"``, ``rules "<a>" and "<b>"``;
- an ID followed by drafted rule names: ``the **<name>** draft``, ``the **<a>** and **<b>** drafts``;
- an ID with section text (``§6``, ``section 4.2``, a section name) or nothing after it.

The RFC 2119 keywords of the trace's parenthesized group are read when present, and the trace is marked planned by
``(planned)`` or ``(planned, <KEYWORD>)``. ``RULE-*`` names count as targets that no document declares. An arrow that
no ID-shaped token follows yields no trace (prose such as "Host → lead → child"), and an arrow outside Decision Outcome
yields none. The parser is pure: it reads no file and resolves nothing; ``services.traces`` computes a trace's state
against the index.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from devkit_agt.features.rules.models.markdown import LineKind, scan
from devkit_core.core import FrontmatterError

from devkit_docs.features.documents.models.ids import ID_SOURCE

ARROW = "→"
RULE_TARGET_PREFIX = "RULE-"
_TARGET_ID = rf"(?:{ID_SOURCE}|RULE-[A-Za-z0-9][A-Za-z0-9_-]*)"
_HEADING = re.compile(r"^ {0,3}(#{1,6})[ \t]+(.*?)[ \t#]*$")
_OUTCOME = re.compile(r"^(?:[0-9]+(?:\.[0-9]+)*\.?[ \t]+)?Decision Outcome\b", re.IGNORECASE)
_ITEM = re.compile(r"^([ \t]*)(?:[-*+]|[0-9]{1,9}[.)])(?:[ \t]+|$)")
# One target: a backticked ID or rule citation, or a plain ID that is no part of a longer word.
_TOKEN = re.compile(
    rf"`(?P<cited>{_TARGET_ID})(?:#(?P<slug>[^`\s]*))?`|(?<![A-Za-z0-9_#/-])(?P<plain>{_TARGET_ID})(?![A-Za-z0-9_#-])"
)
_FRAGMENT = re.compile(r"`#([^`\s]+)`")
_TITLES = re.compile(r'\brules?[ \t]+((?:"[^"]+"(?:[ \t]*(?:,|and|or)[ \t]*)*)+)')
_QUOTED = re.compile(r'"([^"]+)"')
_DRAFTS = re.compile(r"\bthe[ \t]+((?:\*\*[^*]+\*\*(?:[ \t]*(?:,|and)[ \t]*)*)+)[ \t]+drafts?\b")
_BOLD = re.compile(r"\*\*([^*]+)\*\*")
_PAREN = re.compile(r"\(([^()]*)\)")
_KEYWORD = re.compile(r"\b(?:MUST NOT|MUST|SHALL NOT|SHALL|SHOULD NOT|SHOULD|REQUIRED|RECOMMENDED|MAY|OPTIONAL)\b")
_PLANNED = re.compile(r"^\s*planned\s*(?:,|$)", re.IGNORECASE)


@dataclass(frozen=True)
class TraceTarget:
    """One document a trace names: its ID as written (``RULE-*`` included), whether it was backticked, the rule
    fragments, quoted rule titles and drafted rule names that follow it, and its section text (``None`` when the ID
    stands alone or rules follow it)."""

    document: str
    backticked: bool
    slugs: tuple[str, ...] = ()
    titles: tuple[str, ...] = ()
    drafts: tuple[str, ...] = ()
    section: str | None = None

    @property
    def names_rules(self) -> bool:
        return bool(self.slugs or self.titles or self.drafts)

    def to_dict(self) -> dict[str, object]:
        return {
            "document": self.document,
            "backticked": self.backticked,
            "slugs": list(self.slugs),
            "titles": list(self.titles),
            "drafts": list(self.drafts),
            "section": self.section,
        }


@dataclass(frozen=True)
class OutcomeTrace:
    """One trace of a Decision Outcome item: the 1-based ``item_line`` of the item, the ``line`` of its ``→``, the
    trace ``text`` after the arrow (whitespace collapsed), its ``targets`` in order, its RFC 2119 ``keyword`` as
    written in its parenthesized group (``None`` without one) and whether it is marked ``planned``."""

    item_line: int
    line: int
    text: str
    targets: tuple[TraceTarget, ...]
    keyword: str | None = None
    planned: bool = False

    @property
    def drafted(self) -> bool:
        """Whether a target names a drafted rule (``the **<name>** draft``), which reads as planned until it lands."""
        return any(target.drafts for target in self.targets)

    def to_dict(self) -> dict[str, object]:
        return {
            "item_line": self.item_line,
            "line": self.line,
            "text": self.text,
            "targets": [target.to_dict() for target in self.targets],
            "keyword": self.keyword,
            "planned": self.planned,
        }


@dataclass
class _Item:
    line: int
    parts: list[tuple[int, str]] = field(default_factory=list)


def outcome_traces(text: str) -> list[OutcomeTrace]:
    """Every trace of the Decision Outcome items of the decision ``text``, in document order; none without that
    section or with malformed frontmatter."""
    traces: list[OutcomeTrace] = []
    for item in _items(text):
        traces.extend(_item_traces(item))
    return traces


def _items(text: str) -> list[_Item]:
    """The list items of the Decision Outcome section, each with its prose lines."""
    items: list[_Item] = []
    level: int | None = None
    current: _Item | None = None
    blank = False
    try:
        lines = list(scan(text, frontmatter=True))
    except FrontmatterError:
        return []
    for scanned in lines:
        if scanned.kind is not LineKind.PROSE:
            if scanned.kind in (LineKind.FENCE, LineKind.CODE, LineKind.INDENTED):
                current = None
            continue
        content = scanned.text.rstrip("\r")
        heading = _HEADING.match(content)
        if heading is not None:
            depth = len(heading.group(1))
            if level is not None and depth <= level:
                level, current = None, None
            if level is None and _OUTCOME.match(heading.group(2)):
                level = depth
            continue
        if level is None:
            continue
        if not content.strip():
            blank = True
            continue
        if _ITEM.match(content):
            current = _Item(scanned.number)
            items.append(current)
        elif current is None or (blank and not content[0].isspace()):
            current = None
            blank = False
            continue
        blank = False
        current.parts.append((scanned.number, content.strip()))
    return items


def _item_traces(item: _Item) -> list[OutcomeTrace]:
    joined = ""
    starts: list[tuple[int, int]] = []  # (offset in joined, line)
    for number, part in item.parts:
        if joined:
            joined += " "
        starts.append((len(joined), number))
        joined += part
    found: list[OutcomeTrace] = []
    arrows = [index for index, char in enumerate(joined) if char == ARROW]
    for position, arrow in enumerate(arrows):
        end = arrows[position + 1] if position + 1 < len(arrows) else len(joined)
        segment = joined[arrow + 1 : end]
        trace = _trace(segment, item.line, _line_at(starts, arrow))
        if trace is not None:
            found.append(trace)
    return found


def _line_at(starts: list[tuple[int, int]], offset: int) -> int:
    line = starts[0][1]
    for start, number in starts:
        if start > offset:
            break
        line = number
    return line


def _trace(segment: str, item_line: int, line: int) -> OutcomeTrace | None:
    """The trace ``segment`` (the text after one ``→``) holds, or ``None`` when no ID-shaped token opens it."""
    stripped = segment.lstrip()
    first = _TOKEN.match(stripped)
    if first is None:
        return None
    body = _bounded(stripped)
    # A quoted rule title is text, never a target, even when it holds an ID-shaped word.
    masked = _QUOTED.sub(lambda quoted: " " * len(quoted.group(0)), body)
    tokens = list(_TOKEN.finditer(masked))
    targets: list[TraceTarget] = []
    for position, token in enumerate(tokens):
        tail = body[token.end() : tokens[position + 1].start() if position + 1 < len(tokens) else len(body)]
        targets.append(_target(token, tail))
    keyword, planned = _parentheses(body)
    return OutcomeTrace(item_line, line, " ".join(body.split()), tuple(targets), keyword, planned)


def _bounded(segment: str) -> str:
    """``segment`` up to the end of its last parenthesized group holding an RFC 2119 keyword or the planned marker, so
    the prose after a trace's ``(MUST)`` is not read as part of it; the whole segment without such a group."""
    end = None
    for paren in _PAREN.finditer(segment):
        if _KEYWORD.search(paren.group(1)) or _PLANNED.match(paren.group(1)):
            end = paren.end()
    return segment if end is None else segment[:end]


def _target(token: re.Match[str], tail: str) -> TraceTarget:
    """The target ``token`` names, with the fragments, titles, drafted names and section text of ``tail`` (the text up
    to the next target)."""
    cited = token.group("cited")
    document = cited or token.group("plain")
    slugs = [token.group("slug")] if cited and token.group("slug") else []
    slugs += _FRAGMENT.findall(tail)
    titles = [title.strip() for group in _TITLES.findall(tail) for title in _QUOTED.findall(group)]
    drafts = [name.strip() for group in _DRAFTS.findall(tail) for name in _BOLD.findall(group)]
    section = None
    if not (slugs or titles or drafts):
        words = _PAREN.sub(" ", tail).strip(" \t.,;:")
        words = re.sub(r"^(?:and|or)\b|\b(?:and|or)$", "", words).strip(" \t.,;:")
        section = " ".join(words.split()) or None
    return TraceTarget(document, cited is not None, tuple(slugs), tuple(titles), tuple(drafts), section)


def _parentheses(body: str) -> tuple[str | None, bool]:
    """The keyword text of the trace's parenthesized groups (``"MUST"``, ``"MAY, MUST NOT"``) and whether one marks it
    planned."""
    keyword: str | None = None
    planned = False
    for paren in _PAREN.finditer(body):
        content = paren.group(1)
        if _PLANNED.match(content):
            planned = True
            content = content.split(",", 1)[1] if "," in content else ""
        if keyword is None and _KEYWORD.search(content):
            keyword = content.strip()
    return keyword, planned
