"""Read one TLC run: its exit code and output as ``holds``, ``invariant:<name>``, ``temporal`` or ``error``.

TLC v1.7.4 exits ``0`` with "Model checking completed. No error has been found.", ``12`` with "Error: Invariant <Name> is
violated." (or "... is violated by the initial state:") and ``13`` with "Error: Temporal properties were violated." or
"Error: Action property <Name> is violated." (or "Error: Property <position> is violated by the initial state:"). Code
and message must agree and no second verdict may stand beside it; everything else, an evaluation or parse error
included, is an error.
"""

from __future__ import annotations

import re
from collections import deque
from collections.abc import Iterable
from dataclasses import dataclass

from devkit_docs.features.invariant_models.models.manifest import HOLDS, INVARIANT, TEMPORAL

ERROR = "error"
TIMEOUT = "timeout"
TAIL_LINES = 12
_LINE_LIMIT = 300

_HOLDS = "Model checking completed. No error has been found."
_TEMPORAL = re.compile(
    r"Error: (?:Temporal properties were violated\.|Action property \S+ is violated\.|Property .+ is violated by the initial state[.:])"
)
_INVARIANT = re.compile(r"Error: Invariant (\S+) is violated(?: by the initial state)?[.:]")
_EXIT_HOLDS, _EXIT_INVARIANT, _EXIT_TEMPORAL = 0, 12, 13


@dataclass(frozen=True)
class Outcome:
    """``actual`` is the result as reports write it; ``detail`` the lines that explain an error or a timeout."""

    actual: str
    detail: tuple[str, ...] = ()


class OutputScan:
    """The verdict lines and the last lines of a TLC output, read line by line so a long trace stays out of memory."""

    def __init__(self, lines: Iterable[str]) -> None:
        verdicts: dict[str, None] = {}
        tail: deque[str] = deque(maxlen=TAIL_LINES)
        first_error = ""
        for raw in lines:
            line = raw.rstrip()
            if not line:
                continue
            tail.append(line[:_LINE_LIMIT])
            if line.startswith(_HOLDS):
                verdicts[HOLDS] = None
            elif _TEMPORAL.match(line):
                verdicts[TEMPORAL] = None
            elif match := _INVARIANT.match(line):
                verdicts[f"{INVARIANT}:{match.group(1)}"] = None
            if not first_error and line.startswith("Error:"):
                first_error = line[:_LINE_LIMIT]
        self.verdicts = tuple(verdicts)
        self.tail = (*((first_error,) if first_error and first_error not in tail else ()), *tail)


def read_outcome(returncode: int, scan: OutputScan) -> Outcome:
    """The result of a run that ended with ``returncode`` and wrote what ``scan`` read."""
    if len(scan.verdicts) == 1:
        verdict = scan.verdicts[0]
        expected = _EXIT_HOLDS if verdict == HOLDS else _EXIT_TEMPORAL if verdict == TEMPORAL else _EXIT_INVARIANT
        if returncode == expected:
            return Outcome(verdict)
    return Outcome(ERROR, (f"TLC exited {returncode} without one clear result", *scan.tail))


def timed_out(limit: int, scan: OutputScan) -> Outcome:
    """The result of a run stopped at its time limit of ``limit`` seconds."""
    return Outcome(TIMEOUT, (f"no result within timeout_seconds = {limit}", *scan.tail))
