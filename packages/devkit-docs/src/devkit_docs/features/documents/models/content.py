"""UX interactions and their evidence on one captured document graph."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Binding:
    """Keep the document endpoint even when a step or capability fragment fails."""

    written: str
    id: str | None = None
    path: str | None = None
    key: str | None = None
    reason: str | None = None
    line: int | None = None
    text: str | None = None
    fragment: str | None = None
    rule_error: str | None = None


@dataclass(frozen=True, slots=True)
class Occurrence:
    """One interaction row with a one-based line and half-open character span."""

    source: str
    path: str
    line: int
    start: int
    end: int
    occurrence: str
    cells: tuple[str, ...]
    trigger: str
    item: Binding
    steps: tuple[Binding, ...]
    global_reason: str | None
    target: Binding
    capabilities: tuple[Binding, ...]
