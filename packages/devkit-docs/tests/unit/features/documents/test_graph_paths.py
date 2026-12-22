from __future__ import annotations

import json
from dataclasses import replace
from typing import Any

import pytest
from devkit_core.base.errors import ArgumentError

from devkit_docs.features.documents.models.graph import MAX_BYTES, Edge, Graph, Node, Unresolved, View
from devkit_docs.features.documents.services.graph import detail, partners, paths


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
    result = paths(graph, "CAP-A#start", "out", 3, 0, 50)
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
    assert paths(replace(graph, edges=graph.edges[::-1]), "CAP-A#start", "out", 3, 0, 50) == result
    assert result["total"] == 7 and result["next"] is None
    short = paths(graph, "CAP-A#start", "out", 3, 0, 3)
    assert short["truncated"] and short["next"] == 3 and short["paths"] == result["paths"][:3]
    assert short["hops"] == result["hops"][:3]


def test_pages_concatenate_to_the_whole_list_and_each_holds_its_own_hops() -> None:
    graph = _graph(_edge(A, B), _edge(A, C, 10), _edge(B, C), _edge(B, D, 10), _edge(C, D), _edge(D, B))
    whole = paths(graph, A.id, "out", 3, 0, 500)
    assert whole["total"] == len(whole["paths"]) > 6 and whole["next"] is None
    for limit in (1, 2, 4):
        offset: int | None = 0
        listed = []
        while offset is not None:
            page = paths(graph, A.id, "out", 3, offset, limit)
            assert page["total"] == whole["total"] and len(page["paths"]) <= limit
            assert {hop["handle"] for hop in page["hops"]} == {handle for route in page["paths"] for handle in route}
            listed += page["paths"]
            offset = page["next"]
        assert listed == whole["paths"]
    beyond = paths(graph, A.id, "out", 3, whole["total"], 5)
    assert (beyond["paths"], beyond["hops"], beyond["next"], beyond["truncated"]) == ([], [], None, False)


def test_incoming_matches_exact_target_rule_and_joins_by_document_after_hop_one() -> None:
    graph = _graph(
        replace(_edge(B, A), source_rule="other", fragment="start", written="CAP-alias"),
        replace(_edge(B, A, 30), fragment="start-extra"),
        _edge(C, A),
        _edge(C, B, 20),
        _edge(D, C),
    )
    result = paths(graph, "CAP-A#start", "in", 2, 0, 50)
    assert _routes(result) == [["CAP-B->CAP-A"], ["CAP-B->CAP-A", "CAP-C->CAP-B"]]
    first = result["hops"][0]
    assert first["source_rule"] == "other" and first["fragments"] == [{"fragment": "start", "count": 1}]
    assert result["hops"][1]["handle"] == paths(graph, C.id, "out", 1, 0, 50)["hops"][1]["handle"]


def test_grouping_joins_target_rules_and_distinguishes_relations_and_physical_sources() -> None:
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
            replace(_edge(A, B, 70), fragment="to"),
            replace(_edge(A, B, 80), fragment="", rule_error="invalid"),
            _edge(other, B),
        ),
    )
    result = paths(graph, B.id, "in", 1, 0, 50)
    assert len({hop["handle"] for hop in result["hops"]}) == result["total"] == 4
    assert [hop["source_path"] for hop in result["hops"]] == [A.path] * 3 + [other.path]
    bare = result["hops"][1]
    assert bare["relation"] == "REFERENCES" and bare["count"] == 4
    assert bare["fragments"] == [
        {"count": 1},
        {"fragment": "", "count": 1, "rule_error": "invalid"},
        {"fragment": "to", "count": 2},
    ]
    assert None not in bare.values() and "source_rule" not in bare
    with pytest.raises(ArgumentError):
        paths(graph, A.id, "out", 1, 0, 50)
    with pytest.raises(ArgumentError):
        paths(graph, C.id, "in", 1, 0, 50)


def test_rule_seed_counts_and_opens_only_its_part_of_a_pair() -> None:
    cited = [replace(_edge(B, A, start), fragment=rule) for start, rule in ((0, "one"), (10, "two"), (20, "one"))]
    graph = _graph(*cited, _edge(B, A, 30))
    (whole,) = paths(graph, A.id, "in", 1, 0, 50)["hops"]
    (part,) = paths(graph, "CAP-A#one", "in", 1, 0, 50)["hops"]
    assert whole["count"] == 4 and part["count"] == 2 and part["handle"] != whole["handle"]
    assert part["fragments"] == [{"fragment": "one", "count": 2}]
    assert [row["start"] for row in detail(graph, part["handle"], 0, 50)["occurrences"]] == [0, 20]
    assert detail(graph, whole["handle"], 0, 50)["total"] == 4
    # Another rule's citation expires the pair's handle, never the part's.
    assert detail(_graph(*cited), part["handle"], 0, 50)["total"] == 2
    with pytest.raises(ArgumentError):
        detail(_graph(*cited), whole["handle"], 0, 50)
    assert paths(graph, "CAP-A#none", "in", 1, 0, 50)["total"] == 0


@pytest.mark.parametrize("added", [{"fragment": "two"}, {}, {"fragment": "gone", "rule_error": "missing"}])
def test_second_target_rule_expires_the_handle_of_a_one_rule_pair(added: dict[str, str]) -> None:
    cited = [replace(_edge(B, A, start), fragment="one") for start in (0, 10)]
    (whole,) = paths(_graph(*cited), A.id, "in", 1, 0, 50)["hops"]
    (part,) = paths(_graph(*cited), "CAP-A#one", "in", 1, 0, 50)["hops"]
    changed = _graph(*cited, replace(_edge(B, A, 20), **added))
    with pytest.raises(ArgumentError):
        detail(changed, whole["handle"], 0, 50)
    assert detail(changed, part["handle"], 0, 50)["total"] == 2


def test_omitted_hop_keeps_the_reason_and_each_distinct_rule_error() -> None:
    huge = "가" * 24_000
    gone = replace(_edge(A, B), target=Unresolved(B.id, "ambiguous"), fragment=huge)
    (hop,) = paths(_graph(gone), A.id, "out", 1, 0, 50)["hops"]
    assert hop["omitted"] and hop["reason"] == "ambiguous" and "rule_errors" not in hop
    failed = [
        replace(_edge(A, B, start), fragment=rule, rule_error=error)
        for start, rule, error in ((0, huge, "missing"), (10, "x", "invalid"), (20, "y", "missing"), (30, "ok", None))
    ]
    (hop,) = paths(_graph(*failed), A.id, "out", 1, 0, 50)["hops"]
    assert hop["omitted"] and hop["rule_errors"] == ["invalid", "missing"] and "reason" not in hop


def test_partners_are_the_documents_one_hop_away() -> None:
    graph = _graph(_edge(B, A), _edge(B, A, 10), replace(_edge(C, A), fragment="one"), _edge(D, B), _edge(A, D))
    assert partners(graph, A.id, "in") == {B.path, C.path}
    assert partners(graph, "CAP-A#one", "in") == {C.path}
    assert partners(graph, A.id, "out") == {D.path}
    assert partners(_graph(replace(_edge(A, B), target=Unresolved(B.id, "missing"))), A.id, "out") == set()


def test_view_never_changes_a_handle() -> None:
    old = replace(C, history=True)
    graph = Graph(View(history=True), (A, B, old, D), (_edge(A, B), _edge(old, B), _edge(A, B, 10)))
    current = graph.select(View())
    (hop,) = paths(current, B.id, "in", 1, 0, 50)["hops"]
    assert hop in paths(graph, B.id, "in", 1, 0, 50)["hops"]
    assert detail(graph, hop["handle"], 0, 50)["total"] == 2


@pytest.mark.parametrize("reason", ["missing", "ambiguous"])
def test_unresolved_spelling_does_not_join_a_document(reason: str) -> None:
    graph = _graph(replace(_edge(A, B), target=Unresolved(B.id, reason)), _edge(B, C))
    result = paths(graph, A.id, "out", 3, 0, 50)
    assert _routes(result) == [["CAP-A->CAP-B"]]
    hop = result["hops"][0]
    assert "target_path" not in hop and hop["reason"] == reason
    assert paths(graph, B.id, "in", 1, 0, 50)["paths"] == []


def test_same_line_aliases_page_once_in_source_order_and_changed_evidence_expires() -> None:
    first = replace(_edge(A, B), written="CAP-X")
    second = _edge(A, B, 9)
    graph = _graph(second, first)
    hop = paths(graph, A.id, "out", 1, 0, 1)["hops"][0]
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
    result = paths(graph, A.id, "out", 1, 0, 50)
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
    hop = paths(graph, A.id, "out", 1, 0, 1)["hops"][0]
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
    graph = _graph(*(replace(_edge(A, B, i), source_rule=f"{i:03}" + "가" * 200) for i in range(500)))
    result = paths(graph, A.id, "out", 3, 0, 500)
    assert result["truncated"] and 0 < len(result["paths"]) == result["next"] < 500 == result["total"]
    assert _size(result) <= MAX_BYTES
    assert result["paths"] == [[hop["handle"]] for hop in result["hops"]]
    assert all("omitted" not in hop for hop in result["hops"])


def test_hops_that_fit_only_separately_still_advance_every_page() -> None:
    chain = ((A, B, 9_000), (B, C, 8_000), (C, D, 7_500))
    graph = _graph(
        *(
            replace(_edge(source, target), fragment="가" * size, rule_error="missing", relation="SUPERSEDES")
            for source, target, size in chain
        )
    )
    offset: int | None = 0
    pages = []
    while offset is not None:
        page = paths(graph, A.id, "out", 3, offset, 50)
        assert _size(page) <= MAX_BYTES and page["paths"]
        pages.append(page)
        offset = page["next"]
    assert [len(page["paths"]) for page in pages] == [2, 1]
    first, last = pages
    assert not any("omitted" in hop for hop in first["hops"])
    omitted, *others = last["hops"]
    assert omitted == {
        "handle": first["hops"][0]["handle"],
        "count": 1,
        "relation": "SUPERSEDES",
        "rule_errors": ["missing"],
        "proposed": False,
        "omitted": True,
    }
    assert last["truncated"] and last["total"] == 3 and not any("omitted" in hop for hop in others)
