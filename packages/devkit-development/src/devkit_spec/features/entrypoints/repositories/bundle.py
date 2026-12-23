"""The inputs of a spec bundle the derivation reads: ``_Boundary`` lines of ``tasks.md``, targets of ``reconcile.md``.

``tasks.md`` is read through the shared Markdown scanner (``devkit_agt.features.rules.scan``): frontmatter, fenced
and indented code and HTML comments are skipped, and its checklist tasks are the ones ``count_tasks`` counts. Each
``_Boundary:`` line (bold or italic markers around the label allowed, as a list item or not) belongs to the most
recent checklist item; one before any checklist item belongs to task ``0``. Its value continues on the following
lines indented deeper than the label line, up to a blank line, a list item (bullet or ordered), another
``_Boundary:`` line, a line the scanner does not report as prose (a fence, a comment) or a line indented no deeper;
the lines are joined with a space. The value is split on commas; each entry loses backticks and ``(...)``
notes, and a value wrapped in ``**...**`` loses the markers.

``reconcile.md`` frontmatter is read in the shape ``RULE-reconcile-contract`` checks: ``targets`` a list of
mappings with ``file`` and ``resolution``. ``spec.md`` is optional: its ``id`` and ``status`` label the bundle
(the directory name when it has no ID).
"""

from __future__ import annotations

import re
from collections.abc import Collection, Iterator
from dataclasses import dataclass, field
from itertools import takewhile
from pathlib import Path

from devkit_agt.features.rules import LineKind, ScannedLine, scan
from devkit_core.core import FrontmatterError
from devkit_core.core.frontmatter import parse
from devkit_dist.base.invocation import AGENT_INVOCATION as DEVKIT

from devkit_spec.base.errors import (
    EntrypointsInputInvalidError,
    EntrypointsInputMissingError,
    WaveGraphInvalidError,
)

_BOUNDARY_LINE = re.compile(r"^\s*(?:[-*+]\s+)?\**_Boundary\**\s*:\**\s*(.*)$")
_LIST_ITEM = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s")
_BOLD = re.compile(r"^\*\*(.+)\*\*$")
_WAVE_HEADING = re.compile(r"^##[ \t]+Wave\b")
_ATTEMPT_HEADING = re.compile(r"^###\s+Wave\b")
_ATTEMPT = re.compile(r"### Wave ([0-9]+) / attempt ([0-9]+) — (green|red|held)")
TASK_ID = re.compile(r"\[(T-[0-9]{2,})\]")
_GRAPH_FIELD = re.compile(r"^(?:[-*+]\s+)?\**_(?:Depends-On|Exit-Check|Expected-Red)\b")
NOT_APPLICABLE = ("n/a", "none")  # a _Boundary entry that names no path, compared case-insensitively


@dataclass(frozen=True)
class Target:
    """One ``reconcile.md`` target as the derivation reads it."""

    file: str
    resolution: str


@dataclass(frozen=True)
class BoundaryExtension:
    """An exact boundary path with its pre-final extension reason."""

    path: str
    reason: str


@dataclass
class TaskBoundary:
    """The ``_Boundary`` values declared under one task: ``index`` is its 1-based checklist position, ``0`` for
    values before the first task."""

    index: int
    title: str = ""
    values: list[str] = field(default_factory=list)
    extensions: list[BoundaryExtension] = field(default_factory=list)
    requirements: list[str] = field(default_factory=list)
    annotation_errors: list[str] = field(default_factory=list)
    wave_errors_by_line: dict[int, str] = field(default_factory=dict)


@dataclass(frozen=True)
class Bundle:
    """The parsed inputs of one spec bundle; ``dir`` is workspace-relative."""

    dir: str
    spec_id: str
    status: str
    targets: tuple[Target, ...]
    tasks: tuple[TaskBoundary, ...]


def _before_handoffs(line: ScannedLine) -> bool:
    return line.kind is not LineKind.PROSE or line.text.rstrip() != "## Wave handoffs"


def task_prose(text: str) -> Iterator[ScannedLine]:
    """Active graph input up to the first column-zero handoff section."""
    return (line for line in takewhile(_before_handoffs, scan(text, frontmatter=True)) if line.kind is LineKind.PROSE)


def is_wave_marker(line: ScannedLine) -> bool:
    """Whether an active task-section line opts in to the wave grammar."""
    return line.kind is LineKind.PROSE and bool(
        _WAVE_HEADING.match(line.text)
        or (line.task is not None and TASK_ID.search(line.task.title))
        or _GRAPH_FIELD.match(line.text.strip())
    )


@dataclass(frozen=True)
class WaveHandoff:
    """A committed attempt's identity and full entry, excluding separating newlines."""

    wave: int
    attempt: int
    status: str
    content: str


def parse_wave_handoffs(text: str, waves: Collection[int]) -> tuple[WaveHandoff, ...]:
    """Validate the active tail and retain raw entry text for first-parent comparisons.

    An attempt's status is ``green``, ``red`` or ``held``; a ``red`` attempt on the highest declared wave is refused.
    """
    lines = scan(text, frontmatter=True)
    for line in lines:
        if not _before_handoffs(line):
            break
    starts: list[tuple[int, int, str, int]] = []
    latest: dict[int, int] = {}
    for line in lines:
        if line.kind is not LineKind.PROSE:
            continue
        heading = line.text.rstrip()
        if line.task is not None or re.match(r"^ {0,3}##[ \t]+Wave\b", heading):
            raise WaveGraphInvalidError(f"line {line.number}: task or wave heading after Wave handoffs")
        if not _ATTEMPT_HEADING.match(heading.lstrip()):
            continue
        match = _ATTEMPT.fullmatch(heading)
        if not match:
            raise WaveGraphInvalidError(f"line {line.number}: malformed attempt heading: {heading}")
        wave, attempt = int(match[1]), int(match[2])
        if wave <= 0 or wave not in waves or attempt <= latest.get(wave, 0):
            raise WaveGraphInvalidError(f"line {line.number}: undeclared wave or non-increasing attempt: {heading}")
        if match[3] == "red" and wave == max(waves):
            raise WaveGraphInvalidError(f"line {line.number}: red attempt on the final declared wave: {heading}")
        latest[wave] = attempt
        starts.append((wave, attempt, match[3], line.offset))
    entries = []
    for index, (wave, attempt, status, start) in enumerate(starts):
        end = starts[index + 1][3] if index + 1 < len(starts) else len(text)
        entries.append(WaveHandoff(wave, attempt, status, text[start:end].rstrip("\r\n")))
    return tuple(entries)


def parse_boundaries(text: str) -> list[TaskBoundary]:
    """The ``_Boundary`` values of ``tasks.md``, grouped by task."""
    tasks: list[TaskBoundary] = []
    current: TaskBoundary | None = None
    items = 0
    lines = list(takewhile(_before_handoffs, scan(text, frontmatter=True)))
    wave = any(is_wave_marker(line) for line in lines)
    # The open boundary value: its label line's indentation and the text so far, until a line ends it.
    open_indent: int | None = None
    open_line = 0
    value = ""

    def close() -> None:
        nonlocal open_indent, value
        if open_indent is not None and current is not None:
            if wave:
                previous_errors = len(current.annotation_errors)
                _append_wave_boundaries(value, current)
                if len(current.annotation_errors) > previous_errors:
                    current.wave_errors_by_line[open_line] = current.annotation_errors[previous_errors]
                open_indent, value = None, ""
                return
            current.values.extend(split_boundary(value))
            # Preserve existing values; notes are additional evidence, never a new path grammar.
            matches = list(re.finditer(r"\(scope extension:([^)]*)\)", value))
            if value.count("(scope extension:") != len(matches):
                current.annotation_errors.append("Unclosed scope extension annotation")
            start = 0
            for note in matches:
                reason = note[1].strip()
                candidates = split_boundary(value[start : note.start()])
                if not reason or "(" in reason or not candidates:
                    current.annotation_errors.append(
                        "Expected an exact path and one nonempty reason without parentheses"
                    )
                else:
                    current.extensions.append(BoundaryExtension(candidates[-1], reason))
                start = note.end()
        open_indent, value = None, ""

    for scanned in lines:
        prose = scanned.kind is LineKind.PROSE
        line = scanned.text
        stripped = line.strip()
        if open_indent is not None:
            if (
                prose
                and stripped
                and _indent(line) > open_indent
                and not _LIST_ITEM.match(line)
                and not _BOUNDARY_LINE.match(line)
            ):
                value += " " + stripped
                continue
            close()
        if not prose:
            continue
        if scanned.task is not None:
            items += 1
            current = TaskBoundary(index=items, title=scanned.task.title)
            tasks.append(current)
            continue
        if current is not None and re.match(r"^\s*(?:[-*+]\s+)?\**_Requirements:", line):
            current.requirements.extend(re.findall(r"\bAC-\d{2,}(?![A-Za-z0-9-])", line))
        boundary = _BOUNDARY_LINE.match(line)
        if boundary is None:
            continue
        if current is None:
            current = TaskBoundary(index=0)
            tasks.append(current)
        open_indent, open_line, value = _indent(line), scanned.number, boundary.group(1)
    close()
    return tasks


def _append_wave_boundaries(value: str, task: TaskBoundary) -> None:
    """Separate literals on unquoted commas and accept parenthetical notes after whitespace."""
    start = 0
    depth = 0
    note_start: int | None = None
    # A complete code span is one token. Its path can contain commas or parentheses.
    for token in re.finditer(r"`[^`]*`|[`(),]", value + ","):
        char = token[0]
        pos = token.start()
        if char == "`":
            task.annotation_errors.append("Unclosed backtick in boundary declaration")
            return
        if char == "(" and (depth or (pos > start and value[pos - 1].isspace())):
            if note_start is None:
                note_start = pos
            depth += 1
        elif char == ")" and depth:
            depth -= 1
        elif char == "," and not depth:
            literal = value[start : note_start if note_start is not None else pos].strip()
            literal = _BOLD.sub(r"\1", literal)
            if literal.startswith("`") and literal.endswith("`"):
                literal = literal[1:-1]
            if not literal or "`" in literal:
                task.annotation_errors.append("Expected one literal boundary path per entry")
                return
            task.values.append(literal)
            if note_start is not None:
                notes = value[note_start:pos]
                if _strip_notes(notes).strip():
                    task.annotation_errors.append("Unexpected text after boundary note")
                for reason in re.findall(r"\(scope extension:([^)]*)\)", notes):
                    if not reason.strip() or "(" in reason:
                        task.annotation_errors.append("Expected a nonempty extension reason without parentheses")
                    else:
                        task.extensions.append(BoundaryExtension(literal, reason.strip()))
            start, note_start = pos + 1, None
    if depth:
        task.annotation_errors.append("Unclosed parenthetical boundary note")


def _indent(line: str) -> int:
    return len(line) - len(line.lstrip(" \t"))


def _strip_notes(value: str) -> str:
    """Strip balanced parenthetical prose, including calls/backticks/commas inside legacy notes."""
    depth = 0
    out = []
    for character in value:
        if character == "(":
            depth += 1
        elif character == ")" and depth:
            depth -= 1
        elif not depth:
            out.append(character)
    return "".join(out)


def split_boundary(value: str) -> list[str]:
    """The entries of one ``_Boundary`` value."""
    entries = []
    for part in _strip_notes(value).split(","):
        part = part.replace("`", "").strip()
        part = _BOLD.sub(r"\1", part).strip()
        if part:
            entries.append(part)
    return entries


def parse_acceptance_ids(text: str) -> set[str]:
    """Acceptance IDs declared in spec headings, ignoring scanner-excluded examples and comments."""
    return {
        ac
        for line in scan(text, frontmatter=True)
        if line.kind is LineKind.PROSE and line.text.lstrip().startswith("### ")
        for ac in re.findall(r"\[(AC-\d{2,})\]", line.text)
    }


def load_bundle(root: Path, directory: str) -> Bundle:
    """Read the bundle at the workspace-relative ``directory``.

    Raises ``EntrypointsInputMissingError`` without ``tasks.md`` or ``reconcile.md`` and
    ``EntrypointsInputInvalidError`` when one cannot be read or ``reconcile.md`` has no well-formed targets.
    """
    base = root / directory
    if not base.is_dir():
        raise EntrypointsInputMissingError(
            f"no spec bundle directory {directory}",
            target_files=["--spec"],
            fix=f"Pass an existing spec bundle directory ({DEVKIT} docs list spec --history lists them)",
        )
    spec_id, status = base.name, ""
    try:
        spec = parse((base / "spec.md").read_text(encoding="utf-8")).data or {}
    except (OSError, UnicodeDecodeError, FrontmatterError):
        spec = {}
    if isinstance(spec.get("id"), str) and spec["id"].strip():
        spec_id = spec["id"].strip()
    if isinstance(spec.get("status"), str):
        status = spec["status"].strip()
    tasks = parse_boundaries(_read(base / "tasks.md", f"{directory}/tasks.md"))
    targets = parse_targets(_read(base / "reconcile.md", f"{directory}/reconcile.md"), f"{directory}/reconcile.md")
    return Bundle(dir=directory, spec_id=spec_id, status=status, targets=targets, tasks=tuple(tasks))


def _read(path: Path, relative: str) -> str:
    if not path.is_file():
        raise EntrypointsInputMissingError(f"bundle input missing: {relative}", target_files=[relative])
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise EntrypointsInputInvalidError(f"cannot read {relative}: {exc}", target_files=[relative]) from exc


def parse_targets(text: str, relative: str) -> tuple[Target, ...]:
    """Parse reconciliation targets from text without reading files.

    Preserve target order and existing empty-field defaults. ``relative`` identifies the
    source in ``EntrypointsInputInvalidError`` diagnostics; it is not opened or resolved.
    """

    def invalid(problem: str) -> EntrypointsInputInvalidError:
        return EntrypointsInputInvalidError(f"cannot read {relative}: {problem}", target_files=[relative])

    try:
        data = parse(text).data
    except FrontmatterError as exc:
        raise invalid(exc.message) from exc
    if data is None:
        raise invalid("no frontmatter")
    value = data.get("targets") or []
    if not isinstance(value, list):
        raise invalid("targets must be a list")
    targets = []
    for position, entry in enumerate(value, 1):
        if not isinstance(entry, dict) or not isinstance(entry.get("file", ""), str):
            raise invalid(f"targets[{position}] must be a mapping with a string file")
        resolution = entry.get("resolution")
        targets.append(Target(file=entry.get("file", ""), resolution=resolution if isinstance(resolution, str) else ""))
    return tuple(targets)
