"""Knowledge-specific format checks. Identity and reference resolution stay with their own rules."""

from __future__ import annotations

import re
from collections.abc import Iterator
from datetime import date
from typing import Any
from urllib.parse import urlsplit

from devkit_agt.features.rules import RuleContext
from devkit_agt.features.rules.models.markdown import LineKind, scan
from devkit_core.core import FrontmatterError

from devkit_docs.features.documents import Kind, knowledge_entries
from devkit_docs.features.documents.models.ids import kind_of
from devkit_docs.features.documents.models.markdown import body_start
from devkit_docs.features.documents.models.model import KNOWLEDGE_PAGE_TYPES, KnowledgeEntry
from devkit_docs.features.governance.services.documents import FormatProblem, document_index, field_line
from devkit_docs.utils.text import foreign_letters

_ENGLISH = "Write this field in English and put translations on Equivalent: lines in the body"
_EVIDENCE = "Write Evidence: <source> | <passage> | <version> | <YYYY-MM-DD> | <limits> below the claim"
_ENTRY_FIELDS = ("Definition", "When", "Terms")


def glossary_entries(ctx: RuleContext, path: str, text: str, declared: object) -> tuple[KnowledgeEntry, ...]:
    """Use indexed extents even for duplicate IDs. Check headings without a usable ID or type too."""
    if isinstance(declared, str):
        for document in document_index(ctx).by_id.get(declared, ()):
            if document.path == path and document.knowledge_type == "glossary":
                return document.entries
    try:
        start, first = body_start(text)
    except FrontmatterError:
        return ()
    return knowledge_entries(text, start=start, first_line=first)


def material_source(line: str) -> str | None:
    """Return a material ID only for the code span occupying the source cell."""
    if not line.startswith("Evidence:"):
        return None
    source = line.removeprefix("Evidence:").partition("|")[0].strip()
    if source.startswith("`") and source.endswith("`") and kind_of(source[1:-1]) is Kind.MATERIAL:
        return source[1:-1]
    return None


def _http_source(source: str) -> bool:
    if any(char.isspace() for char in source):
        return False
    try:
        url = urlsplit(source)
        _ = url.port  # urlsplit defers numeric and range validation until access.
        return url.scheme in ("http", "https") and bool(url.hostname)
    except ValueError:
        return False


def _evidence_error(line: str) -> str | None:
    cells = [part.strip() for part in line.removeprefix("Evidence:").split("|")]
    if len(cells) != 5 or not all(cells):
        return "Evidence needs five nonblank cells (source, passage, version, date and limits)"
    if material_source(line) is None and not _http_source(cells[0]):
        return "Evidence source must be a backticked material ID or an absolute HTTP(S) URL with a host"
    try:
        if re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", cells[3]):
            date.fromisoformat(cells[3])
            return None
    except ValueError:
        pass
    return "Evidence date must be a calendar date in YYYY-MM-DD form"


def _nonblank(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _header(text: str, data: dict[str, Any], glossary: bool) -> Iterator[FormatProblem]:
    for field in ("id", "title"):
        if not _nonblank(data.get(field)):
            yield FormatProblem(
                f"Knowledge requires a nonblank string '{field}'", f"Set {field}", line=field_line(text, field)
            )
    types = ("glossary",) if glossary else KNOWLEDGE_PAGE_TYPES
    if data.get("type") not in types:
        yield FormatProblem(
            "Knowledge type does not match the file", f"Set type to {' | '.join(types)}", line=field_line(text, "type")
        )
    for field in ("when", "terms"):
        if field == "terms" and field not in data:
            continue
        items = data.get(field)
        if not isinstance(items, list) or (field == "when" and not items) or not all(map(_nonblank, items)):
            yield FormatProblem(
                f"Invalid knowledge '{field}' list",
                "List at least one situation in when" if field == "when" else "List nonblank expressions in terms",
                line=field_line(text, field),
            )
    for field, value in data.items():
        if field in ("area", "status", "entrypoints", "reconcile_id"):
            yield FormatProblem(f"Knowledge has no '{field}' field", f"Remove {field}", line=field_line(text, field))
        if field != "summary" and (foreign_letters(field) or foreign_letters(str(value))):
            yield FormatProblem(f"Knowledge field '{field}' must be English", _ENGLISH, line=field_line(text, field))


def _section(lines: dict[int, str], first: int, last: int, *, glossary: bool) -> Iterator[FormatProblem]:
    counts = dict.fromkeys(_ENTRY_FIELDS, 0)
    evidence = False
    for number in range(first + 1, last + 1):
        line = lines.get(number, "")
        field, colon, value = line.partition(":")
        if colon and field == "Evidence":
            evidence = True
        elif glossary and colon and field in counts:
            counts[field] += 1
            if not value.strip() or foreign_letters(value):
                yield FormatProblem(f"{field} needs a nonblank English expression", _ENGLISH, line=number)

    if glossary:
        if counts["Definition"] != 1:
            yield FormatProblem("Entry needs exactly one Definition: line", "Define this sense once", line=first)
        if not counts["When"]:
            yield FormatProblem("Entry needs a When: line", "Describe when this sense applies", line=first)
    if not evidence:
        yield FormatProblem("Missing Evidence: line", _EVIDENCE, line=first)


def knowledge_problems(ctx: RuleContext, path: str, data: dict[str, Any] | None) -> Iterator[FormatProblem]:
    if data is None:
        yield FormatProblem("Knowledge needs YAML frontmatter", "Set id, type, title, summary and when")
        return
    text = ctx.cache.read_text(path)
    glossary = path.endswith("/glossary.md")
    yield from _header(text, data, glossary)
    lines = {line.number: line.text for line in scan(text, frontmatter=True) if line.kind is LineKind.PROSE}
    for number, line in lines.items():
        if line.startswith("Evidence:") and (error := _evidence_error(line)):
            yield FormatProblem(error, _EVIDENCE, line=number)
    heading = next((number for number, line in lines.items() if line.startswith("# ")), None)
    expected = f"# [{data.get('id', '')}] {data.get('title', '')}"
    if heading is None or lines[heading].rstrip() != expected:
        yield FormatProblem("Knowledge H1 must match id and title", "Write # [<ID>] <Title>", line=heading or 1)
    if not glossary:
        yield from _section(lines, heading or 1, max(lines, default=1), glossary=False)
        return
    entries = glossary_entries(ctx, path, text, data.get("id"))
    if not entries:
        yield FormatProblem("Glossary needs at least one entry", "Write ## <English name> {#<key>}", line=heading or 1)
    for entry in entries:
        if not entry.name or foreign_letters(entry.name):
            yield FormatProblem("Entry needs a nonblank English name", _ENGLISH, line=entry.line)
        yield from _section(lines, entry.line, entry.end_line, glossary=True)
