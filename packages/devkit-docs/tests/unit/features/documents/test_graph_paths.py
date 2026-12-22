from __future__ import annotations

import json
from dataclasses import replace
from typing import Any

import pytest
from devkit_core.base.errors import ArgumentError

from devkit_docs.features.documents.models.graph import MAX_BYTES, Edge, Graph, Node, Unresolved, View
from devkit_docs.features.documents.services.graph import detail, paths


def _node(letter: str) -> Node:
    return Node(f"CAP-{letter}", f"docs/{letter}.md", "active", False, "global")


A, B, C, D = map(_node, "ABCD")


def _edge(source: Node, target: Node, start: int = 0) -> Edge:
    end = start + len(target.id)
    return Edge(source, target, "REFERENCES", str(start), "body", target.id, 1, start + 1, start, end)


def _graph(*edges: Edge) -> Graph:
    return Graph(View(), (A, B, C, D), edges)


def _routes(result: dict[str, Any]) -> list[list[str]]:
    names = {hop["handle"]: f"{hop['source']}->{hop['target']}" for hop in result["hops"]}
    return [[names[handle] for handle in route] for route in result["paths"]]


def _size(result: dict[str, Any]) -> int:
    return len(json.dumps({**result, "notices": []}, ensure_ascii=False, separators=(",", ":")).encode()) + 1


def test_outgoing_keeps_both_routes_and_closes_cycles_in_key_order() -> None:
    graph = _graph(
        _edge(D, A),
        _edge(C, D),
        replace(_edge(A, C), source_rule="start", fragment="elsewhere"),
        _edge(B, D),
        replace(_edge(A, B, 10), source_rule="start"),
        _edge(B, A, 10),
        _edge(A, D, 20),
    )
    result = paths(graph, "CAP-A#start", "out", 3, 50)
    assert _routes(result) == [
        ["CAP-A->CAP-B"],
        ["CAP-A->CAP-C"],
        ["CAP-A->CAP-B", "CAP-B->CAP-A"],
        ["CAP-A->CAP-B", "CAP-B->CAP-D"],
        ["CAP-A->CAP-C", "CAP-C->CAP-D"],
        ["CAP-A->CAP-B", "CAP-B->CAP-D", "CAP-D->CAP-A"],
        ["CAP-A->CAP-C", "CAP-C->CAP-D", "CAP-D->CAP-A"],
    ]
    assert len(result["hops"]) == 6
    assert result["truncated"] is False
    assert paths(replace(graph, edges=graph.edges[::-1]), "CAP-A#start", "out", 3, 7) == result
    short = paths(graph, "CAP-A#start", "out", 3, 3)
    assert short["truncated"] and short["paths"] == result["paths"][:3]
    assert short["hops"] == result["hops"][:3]


def test_incoming_matches_exact_target_rule_and_joins_by_document_after_hop_one() -> None:
    graph = _graph(
        replace(_edge(B, A), source_rule="other", fragment="start", written="CAP-alias"),
        replace(_edge(B, A, 30), fragment="start-extra"),
        _edge(C, A),
        _edge(C, B, 20),
        _edge(D, C),
    )
    result = paths(graph, "CAP-A#start", "in", 2, 50)
    assert _routes(result) == [["CAP-B->CAP-A"], ["CAP-B->CAP-A", "CAP-C->CAP-B"]]
    first = result["hops"][0]
    assert first["source_rule"] == "other" and first["fragment"] == "start"
    assert first["handle"] == paths(graph, "CAP-B#other", "out", 1, 1)["hops"][0]["handle"]


def test_grouping_distinguishes_both_fragments_relations_and_physical_sources() -> None:
    other = replace(A, path="docs/other.md")
    graph = Graph(
        View(),
        (A, other, B),
        (
            _edge(A, B),
            replace(_edge(A, B, 10), relation="DEPENDS_ON"),
            replace(_edge(A, B, 20), source_rule="from", fragment="to"),
            replace(_edge(A, B, 40), source_rule="from"),
            replace(_edge(A, B, 60), fragment="to"),
            replace(_edge(A, B, 80), fragment="", rule_error="invalid"),
            _edge(other, B),
        ),
    )
    result = paths(graph, B.id, "in", 1, 50)
    assert len({hop["handle"] for hop in result["hops"]}) == 7
    assert sorted(hop["source_path"] for hop in result["hops"]) == [A.path] * 6 + [other.path]
    invalid = next(hop for hop in result["hops"] if hop["fragment"] == "")
    assert (invalid["rule_error"], invalid["target_path"]) == ("invalid", B.path)
    with pytest.raises(ArgumentError):
        paths(graph, A.id, "out", 1, 50)
    with pytest.raises(ArgumentError):
        paths(graph, C.id, "in", 1, 50)


@pytest.mark.parametrize("reason", ["missing", "ambiguous"])
def test_unresolved_spelling_does_not_join_a_document(reason: str) -> None:
    graph = _graph(replace(_edge(A, B), target=Unresolved(B.id, reason)), _edge(B, C))
    result = paths(graph, A.id, "out", 3, 50)
    assert _routes(result) == [["CAP-A->CAP-B"]]
    hop = result["hops"][0]
    assert (hop["target_path"], hop["reason"]) == (None, reason)
    assert paths(graph, B.id, "in", 1, 50)["paths"] == []


def test_same_line_aliases_page_once_in_source_order_and_changed_evidence_expires() -> None:
    first = replace(_edge(A, B), written="CAP-X")
    second = _edge(A, B, 9)
    graph = _graph(second, first)
    hop = paths(graph, A.id, "out", 1, 1)["hops"][0]
    assert hop["count"] == 2
    handle = hop["handle"]
    page = detail(_graph(first, second), handle, 0, 1)
    assert page["truncated"] and page["total"] == 2 and page["next"] == 1
    last = detail(graph, handle, page["next"], 1)
    assert not last["truncated"] and last["next"] is None
    items = page["occurrences"] + last["occurrences"]
    assert [(row["written"], row["line"], row["column"]) for row in items] == [("CAP-X", 1, 1), ("CAP-B", 1, 10)]
    assert [(row["start"], row["end"]) for row in items] == [(0, 5), (9, 14)]
    assert detail(graph, handle, 2, 1)["occurrences"] == []
    for changed in (
        _graph(second, replace(first, written="CAP-Y")),
        _graph(second, replace(first, column=4)),
        _graph(second),
        replace(graph, view=View(history=True)),
        replace(graph, view=View(namespace="pkg")),
    ):
        with pytest.raises(ArgumentError) as error:
            detail(changed, handle, 1, 1)
        assert error.value.fix and "devkit docs graph paths" in error.value.fix


def test_oversized_hop_still_opens_and_locator_recovers_exact_citation() -> None:
    fragment = "문" * 24_000
    citation = f"{B.id}#{fragment}"
    source = f"`{citation}` and `{citation}`"
    start = source.index(citation)
    again = source.rindex(citation)
    graph = _graph(
        *(
            replace(_edge(A, B, index), fragment=fragment, end=index + len(citation), rule_error="invalid")
            for index in (again, start)
        )
    )
    result = paths(graph, A.id, "out", 1, 50)
    assert result["truncated"] and _size(result) <= MAX_BYTES
    hop = result["hops"][0]
    assert hop["omitted"] and hop["count"] == 2
    assert result["paths"] == [[hop["handle"]]]
    for offset, index in enumerate((start, again)):
        page = detail(graph, hop["handle"], offset, 1)
        assert page["truncated"] and _size(page) <= MAX_BYTES
        assert page["next"] == (1 if offset == 0 else None)
        (locator,) = page["occurrences"]
        assert locator == {
            "path": A.path,
            "field": "body",
            "line": 1,
            "column": index + 1,
            "start": index,
            "end": index + len(citation),
            "omitted": True,
        }
        assert source[locator["start"] : locator["end"]] == citation


def test_byte_boundary_defers_whole_records_and_retains_replacement_evidence() -> None:
    replacement = replace(
        _edge(A, B), relation="SUPERSEDES", scope="partial", proposed=True, statement="가" * 12_000, statement_line=11
    )
    graph = _graph(replacement, replace(replacement, occurrence="other", start=8, end=13, column=9))
    hop = paths(graph, A.id, "out", 1, 1)["hops"][0]
    assert hop["proposed"]
    page = detail(graph, hop["handle"], 0, 50)
    assert page["truncated"] and page["next"] == 1 and _size(page) <= MAX_BYTES
    last = detail(graph, hop["handle"], 1, 50)
    assert not last["truncated"] and last["next"] is None and _size(last) <= MAX_BYTES
    for result in (page, last):
        (record,) = result["occurrences"]
        assert record["scope"] == "partial" and record["statement"] == replacement.statement
        assert record["statement_line"] == 11 and record["proposed"]


def test_byte_limit_stops_before_an_incomplete_path() -> None:
    graph = _graph(*(replace(_edge(A, B, i), fragment=f"{i:03}" + "가" * 200) for i in range(500)))
    result = paths(graph, A.id, "out", 3, 500)
    assert result["truncated"] and 0 < len(result["paths"]) < 500
    assert _size(result) <= MAX_BYTES
    assert result["paths"] == [[hop["handle"]] for hop in result["hops"]]
    assert all("omitted" not in hop for hop in result["hops"])
