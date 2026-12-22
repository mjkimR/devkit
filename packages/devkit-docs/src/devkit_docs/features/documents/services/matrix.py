"""Group UX routes by matrix coordinate and reopen their ordered source evidence."""

from __future__ import annotations

from base64 import urlsafe_b64encode
from collections import defaultdict
from collections.abc import Iterable
from dataclasses import asdict, dataclass
from functools import cached_property
from hashlib import sha256
from typing import Any

from devkit_core.base.errors import ArgumentError

from devkit_docs.features.documents.models.content import Binding, Occurrence
from devkit_docs.features.documents.models.graph import View
from devkit_docs.features.documents.services.graph import _DATA_BYTES, _encode

type _Coordinate = tuple[str, str, str]
type _Record = dict[str, Any]


def _binding(link: Binding) -> tuple[str, ...]:
    # Group aliases by their resolved endpoint. Keep the attempted association on failure.
    return (
        link.id or "",
        link.path or "",
        link.key or "",
        link.reason or "",
        link.written if link.reason and link.reason != "absent" else "",
    )


def _key(row: Occurrence) -> tuple[Any, ...]:
    return (
        row.source,
        row.path,
        row.trigger,
        _binding(row.item),
        tuple(sorted({_binding(step) for step in row.steps})),
        row.global_reason is not None,
        row.global_reason or "",
        row.cells[2:4],
        _binding(row.target),
        tuple((_binding(cap), cap.written, _fragment(cap), cap.rule_error or "") for cap in row.capabilities),
    )


def _fragment(link: Binding) -> str:
    return "" if link.fragment is None else f"#{link.fragment}"


def _coordinates(row: Occurrence) -> set[_Coordinate]:
    if row.global_reason is not None:
        return {("global", "", "")}
    if not row.steps:
        return {("absent", "", "")}
    return {
        (step.id, step.key, step.path)
        if step.id and step.key and step.path and not step.reason
        else ("unresolved", "", "")
        for step in row.steps
    }


def _ambiguous_ids(rows: Iterable[Occurrence]) -> set[str]:
    paths: dict[str, set[str]] = defaultdict(set)
    for row in rows:
        for link in (*row.steps, row.target, *row.capabilities):
            if link.id and link.path:
                paths[link.id].add(link.path)
    return {name for name, locations in paths.items() if len(locations) > 1}


def _label(link: Binding, ambiguous: set[str], *, citation: bool = False) -> str:
    if link.reason == "absent":
        return "absent"
    label = (link.id or link.written) + _fragment(link)
    if link.id and link.written != link.id and (link.reason or citation):
        label = f"{link.written}{_fragment(link)} ({link.id})"
    if link.key:
        label = f"{label} {link.key}"
    problems = "".join(f" ({problem})" for problem in (link.reason, link.rule_error) if problem)
    return label + problems + (f" [{link.path}]" if link.id in ambiguous else "")


def _item(link: Binding) -> str:
    if link.reason:
        return f"{link.key} ({link.reason})" if link.key else link.reason
    key = link.key or link.written
    return f"{{item:{key}}}" if key in {"absent", "invalid"} else key


def _steps(row: Occurrence, ambiguous: set[str]) -> str:
    if row.global_reason is not None:
        return f"global: {row.global_reason}".rstrip()
    return ", ".join(sorted({_label(step, ambiguous) for step in row.steps})) or "absent"


def _seed(row: Occurrence, direction: str) -> tuple[str, str] | None:
    if direction == "out":
        return row.source, row.path
    if row.target.id and row.target.path and not row.target.reason:
        return row.target.id, row.target.path
    return None


def _tag(row: Occurrence, direction: str) -> str:
    # Locate one physical source and seed without hashing unrelated step or item text.
    return sha256(_encode((_seed(row, direction), row.path, row.trigger))).hexdigest()[:16]


@dataclass(frozen=True)
class _Route:
    rows: tuple[Occurrence, ...]

    @cached_property
    def evidence(self) -> bytes:
        # A multi-step route contributes to many coordinates. Hash its complete evidence once.
        digest = sha256()
        for row in self.rows:
            digest.update(_encode(asdict(row)))
        return digest.digest()

    def handle(self, view: View, matrix: str, direction: str, coordinate: _Coordinate) -> str:
        seed = _seed(self.rows[0], direction)
        assert seed is not None
        context = (view.namespace, view.history, matrix, direction, seed, coordinate)
        digest = sha256(_encode(context) + self.evidence)
        token = urlsafe_b64encode(digest.digest()).decode("ascii").rstrip("=")
        return f"m-{matrix[0]}{direction[0]}-{_tag(self.rows[0], direction)}-{token}"

    def summary(self, view: View, matrix: str, direction: str, coordinate: _Coordinate, ambiguous: set[str]) -> _Record:
        row = self.rows[0]
        result: _Record = {
            "handle": self.handle(view, matrix, direction, coordinate),
            "count": len(self.rows),
            "source": row.source,
            "path": row.path,
            "trigger": row.trigger,
            "item": _item(row.item),
            "steps": _steps(row, ambiguous),
            "from": row.cells[2],
            "to": row.cells[3],
            "target": _label(row.target, ambiguous),
            "capabilities": ", ".join(_label(cap, ambiguous, citation=True) for cap in row.capabilities),
        }
        if matrix == "step-element":
            result["coordinate"] = " ".join(coordinate[:2]).rstrip()
            if coordinate[0] in ambiguous:
                result["coordinate"] += f" [{coordinate[2]}]"
        return result


def _routes(rows: Iterable[Occurrence], matrix: str) -> list[tuple[_Coordinate, _Route]]:
    groups: dict[tuple[Any, ...], dict[str, Occurrence]] = defaultdict(dict)
    for row in rows:
        groups[_key(row)][row.occurrence] = row

    entries: list[tuple[_Coordinate, _Route]] = []
    for key in sorted(groups):
        ordered = sorted(groups[key].values(), key=lambda row: (row.start, row.end, row.occurrence))
        route = _Route(tuple(ordered))
        if matrix == "element-action":
            entries.append((("", "", ""), route))
        else:
            entries.extend((coordinate, route) for coordinate in _coordinates(ordered[0]))
    # Stable sort preserves physical source, trigger and route order within each step.
    return sorted(entries, key=lambda entry: entry[0])


def _page(
    matrix: str,
    direction: str,
    seed: str,
    total: int,
    offset: int,
    limit: int,
    records: Iterable[_Record],
    handle: str | None = None,
) -> _Record:
    items: list[_Record] = []
    report: _Record = {
        "matrix": matrix,
        "direction": direction,
        "seed": seed,
        "total": total,
        "offset": offset,
        "limit": limit,
        "next": None,
        "truncated": False,
    }
    if handle is None:
        report["routes"] = items
        keep = ("handle", "count")
    else:
        report.update(handle=handle, occurrences=items)
        keep = ("path", "line", "start", "end")

    # Reserve the text page summary and continuation command, including a repeated seed.
    budget = _DATA_BYTES - len(_encode(report)) - 512 - len(_encode(seed))
    remaining = budget
    for record in records:
        size = len(_encode(record))
        if size > budget:
            record = {key: record[key] for key in keep} | {"omitted": True}
            size = len(_encode(record))
        cost = size + bool(items)
        if cost > remaining:
            break
        remaining -= cost
        items.append(record)
    if budget < 0 or (not items and offset < total):
        raise ArgumentError(
            "The matrix seed or source locator exceeds the graph output budget.",
            target_files=[seed],
            fix="Shorten the UX document ID or source path and rerun devkit docs graph paths ID --matrix element-action.",
        )
    following = offset + len(items)
    report["next"] = following if following < total else None
    report["truncated"] = following < total or any(item.get("omitted") for item in items)
    return report


def matrix(
    view: View,
    rows: tuple[Occurrence, ...],
    seed: str,
    seed_path: str,
    direction: str,
    matrix: str,
    offset: int,
    limit: int,
) -> _Record:
    """Select only direct interactions of the resolved physical UX seed."""
    selected = [row for row in rows if _seed(row, direction) == (seed, seed_path)]
    ambiguous = _ambiguous_ids(selected)
    routes = _routes(selected, matrix)
    records = (
        route.summary(view, matrix, direction, coordinate, ambiguous)
        for coordinate, route in routes[offset : offset + limit]
    )
    return _page(matrix, direction, seed, len(routes), offset, limit, records)


def detail(view: View, rows: tuple[Occurrence, ...], handle: str, offset: int, limit: int) -> _Record:
    """Use the compact seed tag for lookup only. Check the full context and evidence before returning rows."""
    parts = handle.split("-", 3)
    if len(parts) == 4 and parts[1] in {"ei", "eo", "si", "so"}:
        matrix = "element-action" if parts[1][0] == "e" else "step-element"
        direction = "in" if parts[1][1] == "i" else "out"
        selected = (row for row in rows if _seed(row, direction) is not None and _tag(row, direction) == parts[2])
        for coordinate, route in _routes(selected, matrix):
            if route.handle(view, matrix, direction, coordinate) == handle:
                seed = _seed(route.rows[0], direction)
                assert seed is not None
                records = (asdict(row) for row in route.rows[offset : offset + limit])
                return _page(matrix, direction, seed[0], len(route.rows), offset, limit, records, handle)
    raise ArgumentError(
        "The matrix handle is unknown or its evidence or view has changed.",
        target_files=["HANDLE"],
        fix="Rerun devkit docs graph paths ID with the same --matrix, direction and view and use a fresh handle.",
    )
