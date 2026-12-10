"""Parse the structure of a current-context record (ATX headings outside fenced code blocks)."""

from __future__ import annotations

import re

from devkit_adaptive.features.context.models.record import Record

_FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
_HEADING = re.compile(r"^ {0,3}(#{1,6})(?:[ \t]+(.*?))?[ \t]*$")
_CLOSING = re.compile(r"(?:^|[ \t]+)#+$")
_SOURCE = re.compile(r"^Source:[ \t]*(.*?)[ \t]*$")
_COMMIT_ID = re.compile(r"[0-9a-fA-F]{7,64}")


def _heading(line: str) -> tuple[int, str] | None:
    match = _HEADING.match(line)
    if match is None:
        return None
    text = _CLOSING.sub("", match.group(2) or "").strip()
    return len(match.group(1)), text


def parse_record(text: str) -> Record:
    """The record's first H1 title, the ``Source:`` value of the first non-blank line after that title and every H2
    heading; headings inside fenced code blocks do not count. Without a title, ``source`` is ``None``."""
    title: str | None = None
    source: str | None = None
    awaiting_source = False
    headings: list[str] = []
    fence: str | None = None
    for line in text.splitlines():
        marker = _FENCE.match(line)
        if fence is not None:
            if marker is not None and marker.group(1)[0] == fence[0] and len(marker.group(1)) >= len(fence):
                fence = None
            continue
        if awaiting_source and line.strip():
            awaiting_source = False
            match = _SOURCE.match(line.strip())
            if match is not None and match.group(1):
                source = match.group(1)
                continue
        if marker is not None:
            fence = marker.group(1)
            continue
        found = _heading(line)
        if found is None:
            continue
        level, value = found
        if level == 1 and title is None and value:
            title = value
            awaiting_source = True
        elif level == 2:
            headings.append(value)
    return Record(title, source, tuple(headings))


def missing_headings(record: Record, required: tuple[str, ...]) -> tuple[str, ...]:
    """Each of ``required`` that is no H2 heading of ``record``, in ``required`` order."""
    present = set(record.headings)
    return tuple(heading for heading in dict.fromkeys(required) if heading not in present)


def is_commit_id(source: str) -> bool:
    """Whether ``source`` is a hexadecimal commit ID (abbreviated to at least 7 digits, or full), not a symbolic
    revision such as ``HEAD`` or a branch name."""
    return _COMMIT_ID.fullmatch(source) is not None
