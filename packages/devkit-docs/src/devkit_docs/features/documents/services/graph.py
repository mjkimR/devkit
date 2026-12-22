"""Trace grouped document references and reopen the ordered evidence behind each hop."""

from __future__ import annotations

import json
from collections import defaultdict, deque
from collections.abc import Iterator
from dataclasses import dataclass
from functools import cached_property
from hashlib import sha256
from typing import Any

from devkit_core.base.errors import ArgumentError

from devkit_docs.features.documents.models.graph import EDGE_PROPERTIES, MAX_BYTES, Edge, Graph, Node, Unresolved, View
from devkit_docs.features.documents.models.ids import split_citation

# Leave room for the CLI's empty notices list and final newline.
_DATA_BYTES = MAX_BYTES - 24


def _encode(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf-8", "backslashreplace")


def _key(edge: Edge) -> tuple[str, ...]:
    """Order by authored direction, even when tracing incoming citations."""
    target = edge.target
    return (
        edge.source.id,
        edge.source.path,
        edge.source_rule or "",
        edge.relation,
        target.id if isinstance(target, Node) else target.written,
        target.path if isinstance(target, Node) else "",
        target.reason if isinstance(target, Unresolved) else "",
        # An empty fragment is a malformed citation, distinct from a bare document ID.
        "" if edge.fragment is None else f"#{edge.fragment}",
    )


@dataclass
class _Hop:
    view: View
    edges: list[Edge]

    @cached_property
    def handle(self) -> str:
        digest = sha256(_encode((self.view.namespace, self.view.history, _key(self.edges[0]))))
        for edge in self.edges:
            digest.update(_encode([getattr(edge, name) for name in EDGE_PROPERTIES]))
        return digest.hexdigest()

    def summary(self) -> dict[str, Any]:
        edge = self.edges[0]
        target = edge.target
        return {
            "handle": self.handle,
            "count": len(self.edges),
            "source": edge.source.id,
            "source_path": edge.source.path,
            "source_rule": edge.source_rule,
            "relation": edge.relation,
            "target": target.id if isinstance(target, Node) else target.written,
            "target_path": target.path if isinstance(target, Node) else None,
            "fragment": edge.fragment,
            "reason": target.reason if isinstance(target, Unresolved) else None,
            "rule_error": edge.rule_error,
            "proposed": edge.proposed,
        }


def _groups(graph: Graph) -> Iterator[_Hop]:
    grouped: dict[tuple[str, ...], list[Edge]] = defaultdict(list)
    for edge in graph.edges:
        grouped[_key(edge)].append(edge)
    for key in sorted(grouped):
        edges = grouped[key]
        edges.sort(key=lambda edge: (edge.start, edge.end, edge.occurrence))
        yield _Hop(graph.view, edges)


def _walk(
    graph: Graph, seed: str, direction: str, depth: int, seed_path: str | None
) -> Iterator[tuple[tuple[str, ...], _Hop]]:
    document, rule = split_citation(seed) or (seed, None)
    roots = [node.path for node in graph.nodes if node.id == document and (seed_path is None or node.path == seed_path)]
    if len(roots) != 1:
        raise ArgumentError(
            "The seed must identify one document in the selected graph.",
            target_files=[seed],
            fix="Check the ID, remove --namespace or include --history and rerun devkit docs graph paths ID.",
        )

    incoming = direction == "in"
    adjacent: dict[str, list[_Hop]] = defaultdict(list)
    for hop in _groups(graph):
        edge = hop.edges[0]
        origin = edge.target if incoming else edge.source
        if isinstance(origin, Node):
            adjacent[origin.path].append(hop)

    # Queue only prefixes the caller consumed. Keep visited paths local to each route.
    queue: deque[tuple[tuple[str, ...], tuple[str, ...]]] = deque([((), (roots[0],))])
    while queue:
        prefix, visited = queue.popleft()
        for hop in adjacent[visited[-1]]:
            edge = hop.edges[0]
            if not prefix and rule is not None and rule != (edge.fragment if incoming else edge.source_rule):
                continue
            route = (*prefix, hop.handle)
            yield route, hop
            end = edge.source if incoming else edge.target
            if len(route) < depth and isinstance(end, Node) and end.path not in visited:
                queue.append((route, (*visited, end.path)))


def paths(
    graph: Graph, seed: str, direction: str, depth: int, limit: int, *, seed_path: str | None = None
) -> dict[str, Any]:
    """Trace a canonical seed breadth first. Every path prefix precedes its extensions."""
    hops: dict[str, dict[str, Any]] = {}
    routes: list[list[str]] = []
    truncated = False
    budget = _DATA_BYTES - len(_encode({"hops": [], "paths": [], "truncated": False}))
    remaining = budget
    for route, hop in _walk(graph, seed, direction, depth, seed_path):
        if len(routes) == limit:
            truncated = True
            break
        cost = len(_encode(route)) + bool(routes)
        if hop.handle not in hops:
            record = hop.summary()
            size = len(_encode(record))
            if size + cost > budget:
                keys = ("handle", "count", "relation", "reason", "rule_error", "proposed")
                record = {key: record[key] for key in keys}
                record["omitted"] = True
                truncated = True
                size = len(_encode(record))
            cost += size + bool(hops)
            if cost <= remaining:
                hops[hop.handle] = record
        if cost > remaining:
            truncated = True
            break
        remaining -= cost
        routes.append(list(route))
    return {"hops": list(hops.values()), "paths": routes, "truncated": truncated}


def detail(graph: Graph, handle: str, offset: int, limit: int) -> dict[str, Any]:
    """Rebuild the same view and refuse to page changed evidence."""
    hop = next((item for item in _groups(graph) if item.handle == handle), None)
    if hop is None:
        raise ArgumentError(
            "The graph handle is unknown or its evidence or view has changed.",
            target_files=["HANDLE"],
            fix="Rerun devkit docs graph paths ID with the same view and use a fresh handle.",
        )

    total = len(hop.edges)
    # Reserve space for the longest possible continuation offset or null.
    envelope = {"occurrences": [], "total": total, "next": None, "truncated": False}
    budget = _DATA_BYTES - len(_encode(envelope)) - max(0, len(str(total)) - len("null"))
    remaining = budget
    occurrences: list[dict[str, Any]] = []
    omitted = False
    for edge in hop.edges[offset : offset + limit]:
        record = {"path": edge.source.path, **{name: getattr(edge, name) for name in EDGE_PROPERTIES}}
        size = len(_encode(record))
        if size > budget:
            record = {key: record[key] for key in ("path", "field", "line", "column", "start", "end")}
            record["omitted"] = True
            omitted = True
            size = len(_encode(record))
        cost = size + bool(occurrences)
        if cost > remaining:
            break
        remaining -= cost
        occurrences.append(record)
    following = offset + len(occurrences)
    more = following < total
    return {
        "occurrences": occurrences,
        "total": total,
        "next": following if more else None,
        "truncated": more or omitted,
    }
