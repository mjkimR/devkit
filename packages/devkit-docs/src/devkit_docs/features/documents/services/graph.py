"""Trace grouped document references and reopen the ordered evidence behind each hop."""

from __future__ import annotations

from collections import defaultdict, deque
from collections.abc import Iterator
from dataclasses import dataclass
from functools import cached_property
from hashlib import sha256
from typing import Any

from devkit_core.base.errors import ArgumentError
from devkit_dist.base.invocation import devkit_command

from devkit_docs.features.documents.models.graph import EDGE_PROPERTIES, Edge, Graph, Node, encode
from devkit_docs.features.documents.models.ids import split_citation
from devkit_docs.features.documents.services.graph_page import Record, fill, finish, start


def _key(edge: Edge) -> tuple[str, ...]:
    """Order by authored direction, even when tracing incoming citations."""
    target, path, reason = edge.endpoint
    return (
        edge.source.id,
        edge.source.path,
        edge.source_rule or "",
        edge.relation,
        target,
        path or "",
        reason or "",
    )


@dataclass
class _Hop:
    """The citations from one source passage owner to one target document, or only those of one target rule."""

    edges: list[Edge]
    rule: str | None = None

    @cached_property
    def handle(self) -> str:
        # The view stays out: it shows all citations of a document pair or none.
        # The rule stays in: a new citation of another rule changes the pair, not the part.
        digest = sha256(encode((*_key(self.edges[0]), self.rule)))
        for edge in self.edges:
            digest.update(encode([getattr(edge, name) for name in EDGE_PROPERTIES]))
        return f"h-{digest.hexdigest()[:16]}"

    @cached_property
    def rules(self) -> dict[str | None, list[Edge]]:
        """The citations by target rule, whole-document citations first."""
        grouped: dict[str | None, list[Edge]] = defaultdict(list)
        for edge in self.edges:
            grouped[edge.fragment].append(edge)
        # An empty fragment is a malformed citation, distinct from a bare document ID.
        return dict(sorted(grouped.items(), key=lambda item: (item[0] is not None, item[0] or "")))

    def part(self, rule: str) -> _Hop | None:
        """The citations of one target rule, or ``None`` without any."""
        return _Hop(self.rules[rule], rule) if rule in self.rules else None

    def summary(self) -> Record:
        edge = self.edges[0]
        target, path, reason = edge.endpoint
        fragments = [
            _present({"fragment": rule, "count": len(edges), "rule_error": edges[0].rule_error})
            for rule, edges in self.rules.items()
        ]
        return _present(
            {
                "handle": self.handle,
                "count": len(self.edges),
                "source": edge.source.id,
                "source_path": edge.source.path,
                "source_rule": edge.source_rule,
                "relation": edge.relation,
                "target": target,
                "target_path": path,
                "fragments": fragments,
                "reason": reason,
                "proposed": edge.proposed,
            }
        )

    def omitted(self) -> Record:
        edge = self.edges[0]
        return _present(
            {
                "handle": self.handle,
                "count": len(self.edges),
                "relation": edge.relation,
                "reason": edge.endpoint[2],
                "rule_errors": sorted({edge.rule_error for edge in self.edges if edge.rule_error}) or None,
                "proposed": edge.proposed,
                "omitted": True,
            }
        )


def _present(record: Record) -> Record:
    return {key: value for key, value in record.items() if value is not None}


def _groups(graph: Graph) -> Iterator[_Hop]:
    grouped: dict[tuple[str, ...], list[Edge]] = defaultdict(list)
    for edge in graph.edges:
        grouped[_key(edge)].append(edge)
    for key in sorted(grouped):
        yield _Hop(sorted(grouped[key], key=lambda edge: (edge.start, edge.end, edge.occurrence)))


def _walk(graph: Graph, seed: str, direction: str, depth: int, seed_path: str | None) -> Iterator[tuple[_Hop, ...]]:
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

    # Keep visited paths local to each route.
    queue: deque[tuple[tuple[_Hop, ...], tuple[str, ...]]] = deque([((), (roots[0],))])
    while queue:
        prefix, visited = queue.popleft()
        for hop in adjacent[visited[-1]]:
            edge = hop.edges[0]
            if not prefix and rule is not None:
                part = hop.part(rule) if incoming else hop if edge.source_rule == rule else None
                if part is None:
                    continue
                hop = part
            route = (*prefix, hop)
            yield route
            end = edge.source if incoming else edge.target
            if len(route) < depth and isinstance(end, Node) and end.path not in visited:
                queue.append((route, (*visited, end.path)))


def partners(graph: Graph, seed: str, direction: str, *, seed_path: str | None = None) -> set[str]:
    """The paths of the documents that one hop joins to the seed."""
    ends = (
        hop.edges[0].source if direction == "in" else hop.edges[0].target
        for (hop,) in _walk(graph, seed, direction, 1, seed_path)
    )
    return {end.path for end in ends if isinstance(end, Node)}


def paths(
    graph: Graph, seed: str, direction: str, depth: int, offset: int, limit: int, *, seed_path: str | None = None
) -> dict[str, Any]:
    """Page every path of a canonical seed, breadth first. A page holds each hop that its paths use."""
    hops: dict[str, Record] = {}
    report, remaining = start("paths", {"hops": []}, offset, limit, repeated=seed)
    routes = report["paths"]
    total = 0
    omitted = full = False
    for route in _walk(graph, seed, direction, depth, seed_path):
        total += 1
        if total <= offset or full or len(routes) == limit:
            continue
        handles = [hop.handle for hop in route]
        fresh = {hop.handle: hop.summary() for hop in route if hop.handle not in hops}
        sizes = {handle: len(encode(record)) + 1 for handle, record in fresh.items()}
        cost = len(encode(handles)) + 1
        if not routes:
            # The first path always fits: reduce its largest hops until it does.
            for hop in sorted(route, key=lambda hop: sizes[hop.handle], reverse=True):
                if cost + sum(sizes.values()) <= remaining:
                    break
                fresh[hop.handle] = hop.omitted()
                sizes[hop.handle] = len(encode(fresh[hop.handle])) + 1
                omitted = True
        cost += sum(sizes.values())
        if cost > remaining:
            full = True
            continue
        remaining -= cost
        hops.update(fresh)
        routes.append(handles)
    report["hops"] = list(hops.values())
    return finish(report, "paths", total, omitted=omitted)


def _find(graph: Graph, handle: str) -> _Hop | None:
    """A rule seed lists only its own citations of a pair, so compare every rule's part as well."""
    for hop in _groups(graph):
        if hop.handle == handle:
            return hop
        for rule in hop.rules:
            if rule is not None and (part := hop.part(rule)) and part.handle == handle:
                return part
    return None


def _locator(record: Record) -> Record:
    return {key: record[key] for key in ("path", "field", "line", "column", "start", "end")}


def detail(graph: Graph, handle: str, offset: int, limit: int) -> dict[str, Any]:
    """Page the citations of a hop and refuse changed evidence. ``graph`` holds every document."""
    hop = _find(graph, handle)
    if hop is None:
        raise ArgumentError(
            "The hop handle is unknown or its evidence has changed.",
            target_files=["HANDLE"],
            fix=f"Rerun {devkit_command('docs graph paths ID')} and use a fresh handle.",
        )
    records = (
        {
            "path": edge.source.path,
            **{name: getattr(edge, name) for name in EDGE_PROPERTIES},
            **({"reason": edge.entry_error} if edge.entry_error else {}),
        }
        for edge in hop.edges[offset : offset + limit]
    )
    return fill("occurrences", records, _locator, {}, total=len(hop.edges), offset=offset, limit=limit)
