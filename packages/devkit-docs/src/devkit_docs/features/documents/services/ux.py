"""Shared UX interaction and use case readers for document graphs and governance.

A use case's steps are the ``N.`` list items under its ``Main Success Scenario`` H2 and the ``- **<key>.**`` bullets
under its ``Extensions`` H2 (``2a``, ``*a``, written ``\\*a`` too). A line indented by at least one space continues the
current item; a non-indented line that opens no item ends it, so an intro paragraph, free prose inside Extensions and
the acceptance scenarios' ``Covers`` lines belong to no step. A step cites a screen when one of its lines holds a body
reference (``CAP-DOCS-document-model`` section 3.3) whose canonical target is a ``UX`` ID, so aliases and the
bracket form count and code blocks never do. Main steps open at column 0, so a nested numbered list continues its
step. An extension resumes at the step named by ``resumes at [step] <key>`` (``resumes at the same step`` names the
step it branches from); without that phrase, or for ``*a`` at the same step, it ends the use case.

A UX document's ``element`` is ``screen``, ``modal`` or ``panel``; its ``Interactions`` H2 holds a table whose header
is ``Trigger | Step | From | To | Target | Capability | Feedback``. A Step cell is empty (``-`` and dashes count as
empty), one or more `` `UC-<slug>` <key> `` pairs separated by commas or semicolons, or a global classification
``global: <reason>`` (any case; the reason is opaque text, so no pair is read from it); a Target cell is empty (the
interaction stays on the element), a UX ID, ``close``, ``back`` or ``end``. A panel is named by an element whose
``Content`` H2 cites the panel's UX ID.

Two markers classify an intended coverage gap (``ADR-explicit-ux-coverage-exception-notation``): the global Step cell
above, and the phrase ``off screen: <reason>`` (``off-screen:``, any case) on one of a step's lines, the reason being
the rest of that line without its closing ``)`` and sentence period.
``RULE-ux-coverage`` reports a marker without a reason. ``RULE-ux-links`` ignores both markers.
"""

from __future__ import annotations

import re
from collections.abc import Iterator
from dataclasses import dataclass, field
from itertools import pairwise

from devkit_core.core import FrontmatterError

from devkit_docs.features.documents.models.ids import Kind, kind_of
from devkit_docs.features.documents.models.markdown import VisibleLine, body_start, visible_lines
from devkit_docs.features.documents.models.model import Document
from devkit_docs.features.documents.repositories.index import DocumentIndex

COLUMNS = ("trigger", "step", "from", "to", "target", "capability", "feedback")
EXITS = ("close", "back", "end")
MODAL_EXITS = ("close", "back")
EMPTY_CELLS = frozenset({"", "-", chr(0x2013), chr(0x2014)})  # empty, a hyphen, an en dash or an em dash

_LIST_ITEM = re.compile(r"^[ \t]*(?:[-*+]|[0-9]{1,9}[.)])[ \t]+")
_MARKER = re.compile(r"\{#?item\b", re.IGNORECASE)
_SUFFIX = re.compile(r"(?<=[ \t])\{(#?)item:([a-z][a-z0-9]*(?:-[a-z0-9]+)*)\}$")
_BAR = re.compile(r"(?<!\\)\|")
_H2 = re.compile(r"^##[ \t]+(.+?)[ \t#]*$")
_NUMBERED = re.compile(r"^(?:\d+(?:\.\d+)*\.?[ \t]+)?")
_STEP = re.compile(r"^(\d+)\.[ \t]")
_EXTENSION = re.compile(r"^ {0,3}[-*+][ \t]+\*\*(\\?\*|\d+)([a-z]+)\.\*\*")
_RESUMES = re.compile(
    r"\bresumes?[ \t]+at[ \t]+(?:step[ \t]+)?(\\?\*[a-z]+|\d+[a-z]*|the[ \t]+same[ \t]+step)", re.IGNORECASE
)
_STEP_PAIR = re.compile(r"`(UC-[A-Za-z0-9][A-Za-z0-9_-]*)`[ \t]+(\\?\*[a-z]+|\d+[a-z]*)")
_SEPARATORS = re.compile(r"[\s,;]*")
_GLOBAL = re.compile(r"^global:[ \t]*(.*)$", re.IGNORECASE)
_OFF_SCREEN = re.compile(r"\boff[ -]screen:[ \t]*(.*)$", re.IGNORECASE)


@dataclass(frozen=True, slots=True)
class Step:
    """One main-scenario step or extension of a use case: ``key`` (``3``, ``2a``, ``*a``), its first and last body
    line, ``resumes`` (the key an extension resumes at, ``None`` when it ends the use case or for a main step), the
    canonical UX IDs its lines cite, in order, and ``off_screen``: ``None`` without the phrase, ``""`` for a phrase
    without a reason, else the reason."""

    key: str
    line: int
    end: int
    extension: bool
    resumes: str | None
    screens: tuple[str, ...]
    off_screen: str | None = None


@dataclass(frozen=True, slots=True)
class UseCase:
    """A use case with its parsed steps, main steps first in document order."""

    document: Document
    steps: tuple[Step, ...]

    def step(self, key: str) -> Step | None:
        return next((step for step in self.steps if step.key == key), None)

    @property
    def main(self) -> tuple[Step, ...]:
        return tuple(step for step in self.steps if not step.extension)

    def citing(self, screen: str) -> list[Step]:
        return [step for step in self.steps if screen in step.screens]

    def cited(self) -> set[str]:
        return {screen for step in self.steps for screen in step.screens}

    def next_step(self, step: Step) -> Step | None:
        """The step after ``step``: the next main step, or the step an extension resumes at."""
        if step.extension:
            return self.step(step.resumes) if step.resumes is not None else None
        main = self.main
        position = main.index(step)
        return main[position + 1] if position + 1 < len(main) else None

    def terminal(self, step: Step) -> bool:
        """Whether the element ``step`` cites needs no exit for it."""
        following = self.next_step(step)
        return following is None or not following.screens

    def entries(self) -> set[str]:
        """The elements a person reaches the use case's screens from."""
        found: set[str] = set()
        previous: Step | None = None
        for step in self.main:
            if previous is None or not previous.screens:
                found.update(step.screens)
            previous = step
        for step in self.steps:
            if step.extension:
                found.update(step.screens)
        return found


@dataclass(frozen=True, slots=True)
class StepRef:
    """One `` `UC-<slug>` <key> `` pair of a Step cell: the canonical use case ID and the normalized key."""

    usecase: str
    key: str
    written: str
    complete: bool = True


@dataclass(frozen=True, slots=True)
class Interaction:
    """One row of the Interactions table: its line, the Step cell (raw, its pairs and whether it parses), the
    Target cell (raw, and the canonical UX ID or exit word it names; ``""`` when empty or invalid) and
    ``global_reason``: ``None`` when the cell is not a global classification, ``""`` for one without a reason, else
    the reason. Row and capability offsets are absolute, with exclusive ends. Only the display trigger loses
    a valid item selector. All trimmed cells retain their original spelling."""

    line: int
    step_cell: str
    steps: tuple[StepRef, ...]
    step_valid: bool
    target_cell: str
    target: str
    global_reason: str | None
    start: int
    end: int
    cells: tuple[str, ...]
    capability_span: tuple[int, int]
    trigger: str
    selector: str | None
    selector_error: str | None

    @property
    def step_empty(self) -> bool:
        return self.step_cell.strip() in EMPTY_CELLS

    @property
    def target_valid(self) -> bool:
        return self.target_cell.strip().strip("`").strip() in EMPTY_CELLS or bool(self.target)


@dataclass(frozen=True, slots=True)
class ContentItem:
    """One explicit declaration, retaining duplicates for local resolution."""

    key: str
    line: int
    text: str


@dataclass(slots=True)
class UxDocument:
    """A UX document as the rules read it: ``element`` as written (``None`` when absent), ``section`` the line of
    its Interactions heading (0 when there is none), ``table`` the line of a well-formed header (0 when there is
    none), the rows, the panels its Content cites and the ``usecases`` entries with their lines."""

    document: Document
    element: object
    section: int = 0
    table: int = 0
    items: list[ContentItem] = field(default_factory=list)
    rows: list[Interaction] = field(default_factory=list)
    content: set[str] = field(default_factory=set)
    usecases: list[tuple[str, int]] = field(default_factory=list)

    @property
    def id(self) -> str:
        return self.document.id

    def lists(self, usecase: str) -> bool:
        return any(listed == usecase for listed, _ in self.usecases)

    def targets(self) -> set[str]:
        return {row.target for row in self.rows if row.target and row.target not in EXITS}

    def has_exit(self) -> bool:
        return any(row.target in EXITS or (row.target and row.target != self.id) for row in self.rows)

    def closes(self) -> bool:
        return any(row.target in MODAL_EXITS for row in self.rows)


def _lines(text: str) -> Iterator[tuple[VisibleLine, str]]:
    """Pair Markdown visibility with original text. Assume no header after unclosed frontmatter."""
    try:
        start, first = body_start(text)
    except FrontmatterError:
        start, first = 0, 1
    for line in visible_lines(text, start=start, first_line=first, mask_links=False, keep_id_spans=True):
        yield line, text[line.offset : line.offset + len(line.text)]


def _heading(line: str) -> str | None:
    """The H2 title of ``line`` without a leading section number, lower-cased; ``None`` for any other line."""
    match = _H2.match(line)
    return _NUMBERED.sub("", match.group(1)).strip().lower() if match else None


def _ux_targets(index: DocumentIndex, document: Document, first: int, last: int) -> list[str]:
    """The canonical UX IDs ``document``'s body cites on lines ``first`` to ``last``."""
    found: list[str] = []
    for ref in document.references:
        if ref.field != "body" or not first <= ref.line <= last:
            continue
        target = index.canonical_id(ref.target)
        if kind_of(target) is Kind.UX and target not in found:
            found.append(target)
    return found


def _key(written: str) -> str:
    return written.replace("\\", "")


@dataclass(slots=True)
class _Item:
    key: str
    first: int
    last: int
    extension: bool
    raw: list[str]


def use_case(index: DocumentIndex, document: Document, text: str) -> UseCase:
    """The steps of a use case document."""
    items: list[_Item] = []
    section = ""
    item: _Item | None = None
    for line, raw in _lines(text):
        number = line.number
        title = _heading(raw)
        if title is not None or raw.startswith("#"):
            item = None
            if title is not None:
                section = "main" if "main success scenario" in title else "extensions" if "extension" in title else ""
            continue
        if not section:
            continue
        opened = _STEP.match(raw) if section == "main" else _EXTENSION.match(raw)
        if opened is not None:
            key = opened.group(1) if section == "main" else _key(opened.group(1)) + opened.group(2)
            item = _Item(key, number, number, section == "extensions", [raw])
            items.append(item)
        elif item is not None and raw[:1] in (" ", "\t"):
            item.last = number
            item.raw.append(raw)
        else:
            item = None
    steps: list[Step] = []
    for found in items:
        resumes = None
        if found.extension:
            match = _RESUMES.search(" ".join(line.strip() for line in found.raw))
            resumes = _key(match.group(1)) if match else None
            if resumes is not None and resumes.lower().startswith("the"):
                # "resumes at the same step": the step the extension branches from; ``*a`` has none, so it ends.
                stem = found.key.rstrip("abcdefghijklmnopqrstuvwxyz")
                resumes = stem if stem.isdigit() else None
        screens = tuple(_ux_targets(index, document, found.first, found.last))
        steps.append(
            Step(found.key, found.first, found.last, found.extension, resumes, screens, _off_screen(found.raw))
        )
    return UseCase(document, tuple(steps))


def _off_screen(lines: list[str]) -> str | None:
    """The reason of the first ``off screen:`` phrase on ``lines`` (``""`` without one), ``None`` without a phrase."""
    for line in lines:
        match = _OFF_SCREEN.search(line)
        if match is not None:
            return match.group(1).strip().rstrip(".").rstrip(")").rstrip(".").strip()
    return None


def _global_reason(cell: str) -> str | None:
    """The reason of a ``global: <reason>`` Step cell (``""`` without one), ``None`` for any other cell."""
    match = _GLOBAL.match(cell.strip())
    return match.group(1).strip() if match is not None else None


def _cell_spans(raw: str) -> list[tuple[int, int]]:
    """Trimmed character ranges within a row starting with a bar. Escaped bars remain in their cell."""
    bars = [match.start() for match in _BAR.finditer(raw)]
    end = len(raw.rstrip())
    if bars[-1] != end - 1:
        bars.append(end)
    spans = []
    for left, right in pairwise(bars):
        cell = raw[left + 1 : right]
        start = right - len(cell.lstrip())
        spans.append((start, start + len(cell.strip())))
    return spans


def _marker(raw: str, visible: str, *, declaration: bool) -> tuple[str, str | None, str | None]:
    """Strip a single final marker only when the same suffix is visible outside code and comments."""
    if not _MARKER.search(visible):
        return raw, None, "absent"
    suffix = _SUFFIX.search(raw)
    if (
        suffix is None
        or bool(suffix.group(1)) != declaration
        or visible[suffix.start() :] != suffix.group()
        or _MARKER.search(visible, 0, suffix.start())
    ):
        return raw, None, "invalid"
    return raw[: suffix.start()].rstrip(), suffix.group(2), None


def _step_refs(index: DocumentIndex, cell: str) -> tuple[tuple[StepRef, ...], bool]:
    if cell.strip() in EMPTY_CELLS or _global_reason(cell) is not None:
        return (), True
    pairs = tuple(
        # Preserve every partial match for governance diagnostics. Only whole pairs create graph links.
        StepRef(
            index.canonical_id(m.group(1)),
            _key(m.group(2)),
            m.group(1),
            (m.start() == 0 or cell[m.start() - 1] in " \t,;") and (m.end() == len(cell) or cell[m.end()] in " \t,;"),
        )
        for m in _STEP_PAIR.finditer(cell)
    )
    rest = _SEPARATORS.fullmatch(_STEP_PAIR.sub("", cell)) is not None
    return pairs, bool(pairs) and rest


def _target(index: DocumentIndex, cell: str) -> str:
    value = cell.strip().strip("`").strip()
    if value in EMPTY_CELLS:
        return ""
    if value in EXITS:
        return value
    canonical = index.canonical(value)
    if canonical is not None and canonical[0].kind is Kind.UX:
        return canonical[0].id
    return ""


def ux_document(index: DocumentIndex, document: Document, text: str) -> UxDocument:
    """A UX document's element, Interactions table, Content citations and ``usecases`` entries."""
    screen = UxDocument(document, document.frontmatter.get("element"))
    screen.usecases = [
        (index.canonical_id(ref.target.strip()), ref.line) for ref in document.references if ref.field == "usecases"
    ]
    section = ""
    content: tuple[int, int] | None = None
    header_seen = False
    in_table = False
    last = 0
    for line, raw in _lines(text):
        number = line.number
        if not line.text.strip():
            continue
        last = number
        title = _heading(raw)
        if title is not None:
            if section == "content" and content is not None:
                content = (content[0], number - 1)
            section = (
                "interactions" if title.startswith("interactions") else "content" if title.startswith("content") else ""
            )
            if section == "interactions" and not screen.section:
                screen.section = number
            elif section == "content" and content is None:
                content = (number, number)
            in_table = False
            continue
        if section == "content" and _LIST_ITEM.match(line.text):
            item = raw.rstrip()
            _, key, _ = _marker(item, line.text[: len(item)], declaration=True)
            if key is not None:
                screen.items.append(ContentItem(key, number, raw))
        if section != "interactions" or screen.section == 0:
            continue
        if not raw.lstrip().startswith("|"):
            in_table = False
            continue
        spans = _cell_spans(raw)
        if not header_seen:
            header_seen = True
            if tuple(raw[a:b].lower() for a, b in spans) == COLUMNS:
                screen.table = number
                in_table = True
            continue
        if not in_table:
            continue
        spans.extend([(len(raw), len(raw))] * (len(COLUMNS) - len(spans)))
        cells = tuple(raw[a:b] for a, b in spans)
        if all(set(cell) <= set(":- ") for cell in cells):
            continue  # the delimiter row
        steps, valid = _step_refs(index, cells[1])
        start, end = spans[0]
        trigger, selector, error = _marker(cells[0], line.text[start:end], declaration=False)
        cap_start, cap_end = spans[5]
        screen.rows.append(
            Interaction(
                line=number,
                step_cell=cells[1],
                steps=steps,
                step_valid=valid,
                target_cell=cells[4],
                target=_target(index, cells[4]),
                global_reason=_global_reason(cells[1]),
                start=line.offset,
                end=line.offset + len(raw),
                cells=cells,
                capability_span=(line.offset + cap_start, line.offset + cap_end),
                trigger=trigger,
                selector=selector,
                selector_error=error,
            )
        )
    if content is not None:
        end = content[1] if section != "content" else last
        screen.content = set(_ux_targets(index, document, content[0], max(end, content[0])))
    return screen
