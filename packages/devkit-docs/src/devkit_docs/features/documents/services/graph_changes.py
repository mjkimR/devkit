"""Compare citation multisets and reopen a transition against the same pair of snapshots."""

from __future__ import annotations

import json
from collections import defaultdict, deque
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from hashlib import sha256
from typing import Any, NamedTuple

from devkit_core.base.errors import ArgumentError

from devkit_docs.features.documents.models.graph import MAX_BYTES, Edge, Graph, Node, Unresolved, View


class _Source(NamedTuple):
    source: str
    source_path: str
    source_rule: str | None
    fragment: str | None


class _Side(NamedTuple):
    relation: str
    written: str
    target: str
    target_path: str | None
    reason: str | None
    rule_error: str | None
    scope: str | None
    proposed: bool
    statement: str | None


def _side(edge: Edge) -> _Side:
    target = edge.target
    return _Side(
        edge.relation,
        edge.written,
        target.id if isinstance(target, Node) else target.written,
        target.path if isinstance(target, Node) else None,
        target.reason if isinstance(target, Unresolved) else None,
        edge.rule_error,
        edge.scope,
        edge.proposed,
        edge.statement,
    )


type _Pair = tuple[Edge | None, Edge | None]


@dataclass(frozen=True, slots=True)
class Change:
    source: _Source
    before: _Side | None
    after: _Side | None
    pairs: tuple[_Pair, ...]

    @property
    def kind(self) -> str:
        if self.before is None:
            return "added"
        if self.after is None:
            return "removed"
        if self.before == self.after:
            return "moved"
        if self.before.reason is None and self.after.reason is not None:
            return "lost"
        if self.before.reason is None and self.before.rule_error is None and self.after.rule_error is not None:
            return "lost"
        return "changed"


def _order(edge: Edge) -> tuple[int, int, str]:
    return edge.start, edge.end, edge.occurrence


def _buckets(graph: Graph) -> dict[_Source, list[Edge]]:
    buckets: dict[_Source, list[Edge]] = defaultdict(list)
    for edge in graph.edges:
        source = _Source(edge.source.id, edge.source.path, edge.source_rule, edge.fragment)
        buckets[source].append(edge)
    for edges in buckets.values():
        edges.sort(key=_order)
    return buckets


def _match(
    before: list[Edge], after: list[Edge], key: Callable[[Edge], object]
) -> tuple[list[tuple[Edge, Edge]], list[Edge], list[Edge]]:
    """Consume at most one counterpart per occurrence, preserving source order for the next pass."""
    available: dict[object, deque[Edge]] = defaultdict(deque)
    for edge in after:
        available[key(edge)].append(edge)
    matches: list[tuple[Edge, Edge]] = []
    unmatched = []
    for edge in before:
        if candidates := available.get(key(edge)):
            matches.append((edge, candidates.popleft()))
        else:
            unmatched.append(edge)
    remaining = sorted((edge for queue in available.values() for edge in queue), key=_order)
    return matches, unmatched, remaining


def _evidence(edge: Edge) -> tuple[object, ...]:
    # The occurrence ID embeds a generated ordinal. Inserting an earlier citation can renumber it.
    return _side(edge), edge.field, edge.start, edge.end, edge.line, edge.column, edge.statement_line


def _pairs(before: list[Edge], after: list[Edge], unchanged: bool) -> Iterator[_Pair]:
    if unchanged:
        # A target edit can turn a REFERENCES citation into a DEPENDS_ON prerequisite in place.
        matches, before, after = _match(before, after, lambda e: (e.field, e.start, e.end, e.written))
        for old, new in matches:
            if _evidence(old) != _evidence(new):
                yield old, new
    else:
        _, before, after = _match(before, after, _evidence)
        moves, before, after = _match(before, after, _side)
        yield from moves
        transitions, before, after = _match(before, after, lambda e: e.written)
        yield from transitions
        if len(before) == len(after) == 1:
            yield before[0], after[0]
            return
    for old in before:
        yield old, None
    for new in after:
        yield None, new


def _encode(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf-8", "backslashreplace")


def _sort_key(change: Change) -> tuple[int, str, str, str, bytes]:
    rank = {"lost": 0, "moved": 2}.get(change.kind, 1)
    side = change.before or change.after
    assert side is not None
    return (
        rank,
        change.source.source,
        change.source.source_path,
        side.relation,
        _encode((change.source.source_rule, change.source.fragment, change.before, change.after)),
    )


def groups(before: Graph, after: Graph, unchanged: set[str]) -> tuple[Change, ...]:
    """Pair within a physical source, source rule and target fragment before grouping by meaning."""
    old, new = _buckets(before), _buckets(after)
    changes = []
    for source in old.keys() | new.keys():
        grouped: dict[tuple[_Side | None, _Side | None], list[_Pair]] = defaultdict(list)
        for left, right in _pairs(old.get(source, []), new.get(source, []), source.source_path in unchanged):
            key = (_side(left) if left else None, _side(right) if right else None)
            grouped[key].append((left, right))
        for (prior, current), pairs in grouped.items():
            changes.append(Change(source, prior, current, tuple(pairs)))
    return tuple(sorted(changes, key=_sort_key))


def _citation(edge: Edge | None) -> dict[str, Any] | None:
    if edge is None:
        return None
    return {
        **_side(edge)._asdict(),
        "occurrence": edge.occurrence,
        "field": edge.field,
        "line": edge.line,
        "column": edge.column,
        "start": edge.start,
        "end": edge.end,
        "statement_line": edge.statement_line,
    }


def _occurrence(source: _Source, pair: _Pair) -> dict[str, Any]:
    return {**source._asdict(), "before": _citation(pair[0]), "after": _citation(pair[1])}


def _handle(change: Change, inputs: dict[str, Any]) -> str:
    digest = sha256(_encode(inputs))
    for pair in change.pairs:
        digest.update(_encode(_occurrence(change.source, pair)))
    return digest.hexdigest()


def _summary(change: Change, inputs: dict[str, Any]) -> dict[str, Any]:
    return {
        "kind": change.kind,
        "handle": _handle(change, inputs),
        "count": len(change.pairs),
        **change.source._asdict(),
        "before": change.before._asdict() if change.before else None,
        "after": change.after._asdict() if change.after else None,
    }


def _omit(record: dict[str, Any]) -> dict[str, Any]:
    if "handle" in record:
        return {key: record[key] for key in ("kind", "handle", "count")} | {"omitted": True}
    result = {"source_path": record["source_path"], "omitted": True}
    for name in ("before", "after"):
        side = record[name]
        result[name] = {key: side[key] for key in ("field", "line", "column", "start", "end")} if side else None
    return result


def page(
    changes: tuple[Change, ...],
    before_id: str,
    after_id: str,
    staged: bool,
    view: View,
    detail: str | None,
    offset: int,
    limit: int,
) -> dict[str, Any]:
    """Page whole groups or paired citations. Handles exclude paging options and include the selected inputs."""
    inputs = {
        "before_id": before_id,
        "after_id": after_id,
        "staged": staged,
        "namespace": view.namespace,
        "history": view.history,
    }
    if detail is None:
        key, total = "groups", len(changes)
        records = (_summary(change, inputs) for change in changes[offset : offset + limit])
    else:
        match = next((change for change in changes if _handle(change, inputs) == detail), None)
        if match is None:
            raise ArgumentError(
                "The change handle is unknown or its inputs, view or evidence have changed.",
                target_files=["--detail"],
                fix="Rerun devkit docs graph changes with the same options and use a fresh handle.",
            )
        key, total = "occurrences", len(match.pairs)
        records = (_occurrence(match.source, pair) for pair in match.pairs[offset : offset + limit])
        inputs = {**inputs, "handle": detail}

    items: list[dict[str, Any]] = []
    report = {**inputs, key: items, "total": total, "offset": offset, "limit": limit, "next": None, "truncated": False}
    # Reserve space for notices:[], newline, and the text summary, PAGE and NEXT_CMD lines.
    # Text also repeats before_/after_ on each side's fields and wraps each record in a sentinel.
    budget = MAX_BYTES - len(_encode(report)) - 2048 - len(_encode(view.namespace))
    if budget < 0:
        raise ArgumentError(
            "The selected view exceeds the graph output budget.",
            target_files=["--namespace"],
            fix="Rerun devkit docs graph changes without --namespace.",
        )
    remaining = budget
    for record in records:
        cost = len(_encode(record)) + 256
        if cost > budget:
            record = _omit(record)
            cost = len(_encode(record)) + 256
        if cost > remaining:
            if not items:
                raise ArgumentError(
                    "The citation locator exceeds the graph output budget.",
                    target_files=["--detail"],
                    fix="Rerun devkit docs graph changes without --detail to review the grouped changes.",
                )
            break
        items.append(record)
        remaining -= cost
    following = offset + len(items)
    if following < total:
        report["next"] = following
    report["truncated"] = following < total or any(item.get("omitted") for item in items)
    return report
