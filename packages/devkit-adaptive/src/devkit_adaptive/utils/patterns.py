"""Path patterns of boundary scopes and ``boundary.hub_only`` (CAP-DLV-adaptive-kernel ``glob-scope``).

The dialect is the rule settings override ``path`` of ``devkit rules`` (``validate_pattern`` and ``match_path`` of
``devkit_agt.features.rules.models.settings``), reimplemented because ``devkit-adaptive`` does not depend on
``devkit-agt``: a worktree-relative ``/`` pattern matched segment by segment, ``**`` as a whole segment for zero or
more segments and every other segment matched with ``fnmatch.fnmatchcase``. An entry is a pattern when it holds a
glob character; a literal entry is a whole-segment prefix, and ``.`` (``ROOT``) covers everything.
"""

import fnmatch
from functools import cache

GLOB_CHARACTERS = "*?["
ROOT = "."
GLOBSTAR = "**"
_STAR = ("*", "")
_ANY = ("?", "")
# Two points outside every class or literal range, so a negated class meets ``?`` or another negated class.
_OUTSIDE = ("\x01", "\U0010ffff")


def is_pattern(entry: str) -> bool:
    """Whether ``entry`` holds a glob character (``*``, ``?`` or ``[``)."""
    return any(char in entry for char in GLOB_CHARACTERS)


def validate(entry: str) -> str:
    """``entry`` as a pattern without its trailing ``/``; ``ValueError`` naming the reason when it is not one.

    Refused as in the rules dialect: an empty value, a leading ``/``, a ``\\`` or ``:``, an empty, ``.`` or ``..``
    segment and ``**`` inside a segment; refused in addition: an unclosed ``[``, which ``fnmatch`` reads literally.
    """
    pattern = entry[:-1] if entry.endswith("/") and entry != "/" else entry
    if not pattern.strip():
        raise ValueError("a pattern must not be empty")
    if pattern.startswith("/"):
        raise ValueError("a pattern is relative to the worktree root; a leading / is not allowed")
    if "\\" in pattern or ":" in pattern:
        raise ValueError("a pattern uses / separators; \\ and : are not allowed")
    for segment in pattern.split("/"):
        if segment in {"", ".", ".."}:
            raise ValueError("a pattern has no empty, . or .. segment")
        if GLOBSTAR in segment and segment != GLOBSTAR:
            raise ValueError("** must be a whole segment")
        _tokens(segment)
    return pattern


def covers(pattern: str, path: str) -> bool:
    """Whether ``pattern`` matches ``path`` or one of its ancestor directories (``path`` is worktree-relative)."""
    return _match((*pattern.split("/"), GLOBSTAR), tuple(path.split("/")))


def intersects(first: str, second: str) -> bool:
    """Whether some path is covered by both entries, each a literal prefix, ``.`` or a pattern."""
    return _meet(_segments(first), _segments(second))


def _segments(entry: str) -> tuple[str, ...]:
    if entry == ROOT:
        return (GLOBSTAR,)
    return (*entry.split("/"), GLOBSTAR)


def _match(parts: tuple[str, ...], segments: tuple[str, ...]) -> bool:
    # Dynamic programming as in the rules dialect keeps repeated ``**`` bounded to O(pattern * path).
    following = [False] * len(segments) + [True]
    for part in reversed(parts):
        current = [False] * (len(segments) + 1)
        for index in range(len(segments), -1, -1):
            if part == GLOBSTAR:
                current[index] = following[index] or (index < len(segments) and current[index + 1])
            elif index < len(segments):
                current[index] = fnmatch.fnmatchcase(segments[index], part) and following[index + 1]
        following = current
    return following[0]


def _meet(first: tuple[str, ...], second: tuple[str, ...]) -> bool:
    """Whether the segment sequences ``first`` and ``second`` match a common path."""

    @cache
    def reach(i: int, j: int) -> bool:
        if i == len(first) and j == len(second):
            return True
        a = first[i] if i < len(first) else None
        b = second[j] if j < len(second) else None
        if a == GLOBSTAR and (reach(i + 1, j) or (b is not None and reach(i, j + 1))):
            return True
        if b == GLOBSTAR and (reach(i, j + 1) or (a is not None and reach(i + 1, j))):
            return True
        return (
            a is not None and b is not None and GLOBSTAR not in (a, b) and _segment_meet(a, b) and reach(i + 1, j + 1)
        )

    return reach(0, 0)


@cache
def _segment_meet(first: str, second: str) -> bool:
    """Whether one nonempty segment name without ``/`` matches both segment patterns."""
    if not is_pattern(first):
        return fnmatch.fnmatchcase(first, second)
    if not is_pattern(second):
        return fnmatch.fnmatchcase(second, first)
    a, b = _tokens(first), _tokens(second)
    seen: set[tuple[int, int]] = set()
    stack = [(0, 0)]
    while stack:
        i, j = stack.pop()
        if (i, j) in seen:
            continue
        seen.add((i, j))
        if i == len(a) and j == len(b):
            return True
        # ``*`` matches nothing (skip it) or one more character (stay on it while the other side consumes one).
        if i < len(a) and a[i] == _STAR:
            stack.append((i + 1, j))
        if j < len(b) and b[j] == _STAR:
            stack.append((i, j + 1))
        if i < len(a) and j < len(b) and _common_character(a[i], b[j]):
            stack.append((i if a[i] == _STAR else i + 1, j if b[j] == _STAR else j + 1))
    return False


def _tokens(segment: str) -> tuple[tuple[str, str], ...]:
    """``segment`` as ``fnmatch`` tokens: ``("*", "")``, ``("?", "")``, ``("[", class text)`` or ``("", char)``.

    A class follows ``fnmatch``: an optional ``!`` and a leading ``]`` belong to it, the next ``]`` closes it; an
    unclosed ``[`` is ``ValueError``.
    """
    tokens: list[tuple[str, str]] = []
    index = 0
    while index < len(segment):
        char = segment[index]
        if char == "*":
            if not tokens or tokens[-1] != _STAR:
                tokens.append(_STAR)
        elif char == "?":
            tokens.append(_ANY)
        elif char == "[":
            end = index + 1
            if end < len(segment) and segment[end] == "!":
                end += 1
            if end < len(segment) and segment[end] == "]":
                end += 1
            end = segment.find("]", end)
            if end < 0:
                raise ValueError("a [ character class must be closed by ]")
            tokens.append(("[", segment[index : end + 1]))
            index = end
        else:
            tokens.append(("", char))
        index += 1
    return tuple(tokens)


def _accepts(token: tuple[str, str], char: str) -> bool:
    kind, text = token
    if kind == "":
        return char == text
    if kind == "[":
        return fnmatch.fnmatchcase(char, text)
    return True


def _common_character(first: tuple[str, str], second: tuple[str, str]) -> bool:
    """Whether one character other than ``/`` is accepted by both tokens.

    A token accepts a union of character ranges whose bounds are characters of its text, so a common character exists
    exactly when one exists among those characters, their neighbors and two points outside every range.
    """
    candidates: set[str] = set(_OUTSIDE)
    for char in first[1] + second[1]:
        point = ord(char)
        candidates.update(chr(value) for value in (point - 1, point, point + 1) if 0 < value <= 0x10FFFF)
    candidates.discard("/")
    return any(_accepts(first, char) and _accepts(second, char) for char in candidates)
