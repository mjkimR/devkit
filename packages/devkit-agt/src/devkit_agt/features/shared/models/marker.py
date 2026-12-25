"""The marker of a shared symbol: three comment lines directly above its definition.

```python
# [SHARED: check_page topic=paging summary="Validate list paging arguments"]
# [USE_WHEN: "adding --limit and --offset to a listing command that can return every item"]
# [NOT_WHEN: "adding a listing command that must cap the page size"]
def check_page(limit: int, offset: int) -> None: ...
```

``parse_markers`` reads one file. The topic map and the rules of the ``harness`` bundle share this grammar.
"""

from __future__ import annotations

import io
import json
import re
import tokenize
from dataclasses import dataclass
from pathlib import PurePosixPath

SHARED = "SHARED"
SEPARATE = "SEPARATE"
_CONDITIONS = ("USE_WHEN", "NOT_WHEN")
_FIELDS = frozenset({"topic", "kind", "summary"})

# The comment prefix per file suffix; a file with another suffix is not scanned.
COMMENTS = {
    **dict.fromkeys((".py", ".pyi", ".rb", ".sh"), "#"),
    **dict.fromkeys((".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx", ".mts", ".cts", ".svelte", ".vue"), "//"),
    **dict.fromkeys((".cs", ".go", ".java", ".kt", ".rs", ".swift"), "//"),
}
SUFFIXES = tuple(COMMENTS)

_LINE = re.compile(r"\[([A-Z_]+):(.*)")
_VALUE = r'"(?:[^"\\]|\\.)*"|[^\s"\[\]=\\]+'
_FIELD = re.compile(rf"\s+([a-z_]+)=({_VALUE})(?=\s|\Z)")
_NAME = re.compile(r"[^\s\"\[\]=\\]+")

_PYTHON = re.compile(r"(?:async\s+)?def\s+(\w+)|class\s+(\w+)|type\s+(\w+)|(\w+)\s*(?::[^=]+)?=(?!=)")
_SCRIPT = re.compile(
    r"(?:export\s+)?(?:default\s+)?(?:declare\s+)?(?:abstract\s+)?(?:async\s+)?"
    r"(?:function\b\s*\*?|class\b|const\s+enum\b|const\b|let\b|var\b|interface\b|type\b|enum\b|namespace\b)\s*(?!(?:extends|implements)\b)([\w$]+)"
)
# Declaration pattern per suffix; for a language without one, a name mismatch is never reported.
_DECLARATIONS = {
    **dict.fromkeys((".py", ".pyi"), _PYTHON),
    **dict.fromkeys((".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx", ".mts", ".cts", ".vue"), _SCRIPT),
}


@dataclass(frozen=True)
class Marker:
    """One shared symbol. ``declared`` is the name found below the marker, ``None`` when no declaration was identified."""

    symbol: str
    topic: str
    kind: str | None
    summary: str
    use_when: str
    not_when: str
    line: int
    declared: str | None = None


@dataclass(frozen=True)
class MarkerProblem:
    """A marker line that breaks the grammar."""

    line: int
    message: str


def comment_lines(text: str, path: str) -> dict[int, str]:
    """The whole-line comments of a file by line number, without prefix; ``{}`` for a suffix outside ``COMMENTS``.

    A Python file counts real comment tokens only, so a marker inside a string is none. When it cannot be tokenized,
    every line that looks like a comment counts.
    """
    text = text.removeprefix("\ufeff")
    suffix = PurePosixPath(path).suffix
    prefix = COMMENTS.get(suffix)
    if prefix is None:
        return {}
    if prefix == "#" and suffix != ".sh" and suffix != ".rb":
        try:
            return {
                token.start[0]: token.string.removeprefix("#").strip()
                for token in tokenize.generate_tokens(io.StringIO(text).readline)
                if token.type == tokenize.COMMENT and not token.line[: token.start[1]].strip()
            }
        except (tokenize.TokenError, SyntaxError):
            pass
    return {
        number: line.strip().removeprefix(prefix).strip()
        for number, line in enumerate(text.split("\n"), 1)
        if line.strip().startswith(prefix)
    }


def marker_line(comment: str) -> tuple[str, str] | None:
    """The kind and the text after the colon of a ``[KIND: ...`` comment, the closing bracket included; else ``None``."""
    found = _LINE.match(comment)
    return (found[1], found[2].strip()) if found else None


def _closed(kind: str, body: str) -> str:
    if not body.endswith("]"):
        raise ValueError(f"the {kind} line does not end with ]")
    return body[:-1].strip()


def _text(raw: str) -> str:
    """A field value: a JSON string or a bare word."""
    if not raw.startswith('"'):
        return raw
    try:
        return str(json.loads(raw))
    except json.JSONDecodeError as exc:
        raise ValueError(f"{raw} is not a JSON string") from exc


def parse_fields(kind: str, body: str, allowed: frozenset[str]) -> tuple[str, dict[str, str]]:
    """``<name> key=value ...]`` of a ``kind`` line as name and fields; ``ValueError`` names the defect."""
    rest = _closed(kind, body)
    name = _NAME.match(rest)
    if name is None or "=" in rest[: name.end() + 1]:
        raise ValueError(f"the {kind} line must start with a name")
    fields: dict[str, str] = {}
    position = name.end()
    while position < len(rest):
        field = _FIELD.match(rest, position)
        if field is None:
            raise ValueError(f"the {kind} line has an unreadable field at {rest[position:].strip()[:40]!r}")
        key, raw = field[1], field[2]
        if key not in allowed:
            raise ValueError(f"the {kind} line has the unknown key {key}")
        if key in fields:
            raise ValueError(f"the {kind} line repeats the key {key}")
        fields[key] = _text(raw)
        position = field.end()
    return name[0], fields


def _condition(kind: str, body: str) -> str:
    value = _closed(kind, body)
    if not value.startswith('"'):
        raise ValueError(f"the {kind} line must hold one JSON string")
    text = _text(value)
    if not text.strip():
        raise ValueError(f"the {kind} line is empty")
    return text


def _declared(lines: list[str], start: int, comments: dict[int, str], path: str) -> str | None:
    """The name declared by the first line from ``start`` that is neither a comment nor part of a decorator."""
    pattern = _DECLARATIONS.get(PurePosixPath(path).suffix)
    if pattern is None:
        return None
    depth = 0
    for number in range(start, len(lines) + 1):
        line = lines[number - 1].strip()
        if depth == 0 and number in comments:
            continue
        if depth or line.startswith("@"):
            depth = max(0, depth + sum(map(line.count, "([{")) - sum(map(line.count, ")]}")))
            continue
        found = pattern.match(line)
        return next((name for name in found.groups() if name), None) if found else None
    return None


def _marker(block: list[tuple[int, str, str]], lines: list[str], comments: dict[int, str], path: str) -> Marker:
    line, _, body = block[0]
    if tuple(kind for _, kind, _ in block[1:]) != _CONDITIONS:
        raise ValueError("one USE_WHEN line and one NOT_WHEN line must follow the SHARED line, in this order")
    symbol, fields = parse_fields(SHARED, body, _FIELDS)
    for key in ("topic", "summary"):
        if not fields.get(key, "").strip():
            raise ValueError(f"the SHARED line needs {key}")
    use_when, not_when = (_condition(kind, text) for _, kind, text in block[1:])
    after = block[-1][0] + 1
    if PurePosixPath(path).suffix == ".svelte":
        declared: str | None = PurePosixPath(path).stem
    else:
        if after > len(lines) or not lines[after - 1].strip():
            raise ValueError("the marker must stand directly above the definition")
        declared = _declared(lines, after, comments, path)
    return Marker(symbol, fields["topic"], fields.get("kind"), fields["summary"], use_when, not_when, line, declared)


def parse_markers(text: str, path: str) -> tuple[list[Marker], list[MarkerProblem]]:
    """The markers of one file and the lines that break the grammar, both in file order.

    ``path`` selects the comment syntax and the declaration pattern by its suffix. A broken marker is only a problem,
    never a marker. Topics are not checked here: the configuration lists them.
    """
    if f"[{SHARED}:" not in text and not any(f"[{kind}:" in text for kind in _CONDITIONS):
        return [], []
    comments = comment_lines(text, path)
    lines = text.split("\n")
    markers: list[Marker] = []
    problems: list[MarkerProblem] = []
    done = 0
    for number, comment in comments.items():
        found = marker_line(comment)
        if number <= done or found is None or found[0] not in (SHARED, *_CONDITIONS):
            continue
        if found[0] != SHARED:
            problems.append(MarkerProblem(number, f"the {found[0]} line follows no SHARED line"))
            continue
        block = [(number, *found)]
        while (following := marker_line(comments.get(block[-1][0] + 1, ""))) and following[0] in _CONDITIONS:
            block.append((block[-1][0] + 1, *following))
        done = block[-1][0]
        try:
            markers.append(_marker(block, lines, comments, path))
        except ValueError as exc:
            problems.append(MarkerProblem(number, str(exc)))
            # The rest of the broken block belongs to the same problem.
            while (rest := comments.get(done + 1)) is not None and (marker_line(rest) or ("",))[0] != SHARED:
                done += 1
    return markers, problems
