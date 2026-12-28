"""Compare citation multisets and reopen a transition against the same pair of snapshots."""

from __future__ import annotations

import re
from collections import defaultdict, deque
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from hashlib import sha256
from typing import Any, NamedTuple

from devkit_core.base.errors import ArgumentError
from devkit_dist.base.invocation import devkit_command

from devkit_docs.features.documents.models.graph import Edge, Graph, View, encode
from devkit_docs.features.documents.services.graph_page import Record, fill

_HANDLE = re.compile(r"c-([ws])([ch])-[0-9a-f]{16}(?:-(.+))?")
# Text repeats before_ or after_ on the fields of both sides.
_OVERHEAD = 256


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
    target, path, reason = edge.endpoint
    return _Side(
        edge.relation,
        edge.written,
        target,
        path,
        reason,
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
        # A glossary can disappear even when its entry was already missing.
        if self.before.target_path is not None and self.after.target_path is None:
            return "lost"
        if not (self.before.reason or self.before.rule_error) and (self.after.reason or self.after.rule_error):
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


def _sort_key(change: Change) -> tuple[int, str, str, str, bytes]:
    rank = {"lost": 0, "moved": 2}.get(change.kind, 1)
    side = change.before or change.after
    assert side is not None
    return (
        rank,
        change.source.source,
        change.source.source_path,
        side.relation,
        encode((change.source.source_rule, change.source.fragment, change.before, change.after)),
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


def _handle(change: Change, staged: bool, view: View) -> str:
    """Name the side and view that rebuild the group. The digest leaves both snapshot IDs out, so that an unrelated
    edit or commit keeps the handle valid."""
    digest = sha256(encode((staged, view.namespace, view.history)))
    for pair in change.pairs:
        digest.update(encode(_occurrence(change.source, pair)))
    suffix = "" if view.namespace is None else f"-{view.namespace}"
    return f"c-{'s' if staged else 'w'}{'h' if view.history else 'c'}-{digest.hexdigest()[:16]}{suffix}"


def selection(handle: str) -> tuple[bool, View]:
    """The side and view that a change handle names."""
    match = _HANDLE.fullmatch(handle)
    if match is None:
        raise stale(False, View())
    side, history, namespace = match.groups()
    return side == "s", View(namespace, history == "h")


def stale(staged: bool, view: View) -> ArgumentError:
    options = " --staged" * staged + " --history" * view.history
    if view.namespace is not None:
        options += f" --namespace {view.namespace}"
    return ArgumentError(
        "The change handle is unknown or its evidence has changed.",
        target_files=["HANDLE"],
        fix=f"Rerun {devkit_command(f'docs graph changes{options}')} and use a fresh handle.",
    )


def _summary(change: Change, staged: bool, view: View) -> Record:
    return {
        "kind": change.kind,
        "handle": _handle(change, staged, view),
        "count": len(change.pairs),
        **change.source._asdict(),
        "before": change.before._asdict() if change.before else None,
        "after": change.after._asdict() if change.after else None,
    }


def _locators(record: Record) -> Record:
    result: Record = {"source_path": record["source_path"]}
    for name in ("before", "after"):
        side = record[name]
        result[name] = {key: side[key] for key in ("field", "line", "column", "start", "end")} if side else None
    return result


def _inputs(before_id: str, after_id: str, staged: bool, view: View) -> Record:
    return {
        "before_id": before_id,
        "after_id": after_id,
        "staged": staged,
        "namespace": view.namespace,
        "history": view.history,
    }


def page(
    changes: tuple[Change, ...], before_id: str, after_id: str, staged: bool, view: View, offset: int, limit: int
) -> Record:
    """Page whole groups."""
    return fill(
        "groups",
        (_summary(change, staged, view) for change in changes[offset : offset + limit]),
        lambda record: {key: record[key] for key in ("kind", "handle", "count")},
        _inputs(before_id, after_id, staged, view),
        total=len(changes),
        offset=offset,
        limit=limit,
        repeated=view.namespace or "",
        overhead=_OVERHEAD,
    )


def detail(
    changes: tuple[Change, ...],
    before_id: str,
    after_id: str,
    staged: bool,
    view: View,
    handle: str,
    offset: int,
    limit: int,
) -> Record:
    """Page the paired citations of one group and refuse changed evidence."""
    match = next((change for change in changes if _handle(change, staged, view) == handle), None)
    if match is None:
        raise stale(staged, view)
    return fill(
        "occurrences",
        (_occurrence(match.source, pair) for pair in match.pairs[offset : offset + limit]),
        _locators,
        {**_inputs(before_id, after_id, staged, view), "handle": handle},
        total=len(match.pairs),
        offset=offset,
        limit=limit,
        repeated=handle,
        overhead=_OVERHEAD,
    )
