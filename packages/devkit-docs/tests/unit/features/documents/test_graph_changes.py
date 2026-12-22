from __future__ import annotations

import json
from dataclasses import replace
from typing import Any

import pytest
from devkit_core.base.errors import ArgumentError

from devkit_docs.features.documents.models.graph import MAX_BYTES, Edge, Graph, Node, Unresolved, View
from devkit_docs.features.documents.services.graph_changes import Change, detail, groups, page, selection

SOURCE = Node("CAP-A", "docs/a.md", "active", False, "global")
TARGET = Node("CAP-B", "docs/b.md", "active", False, "global")
MISSING = Unresolved(TARGET.id, "missing")


def _edge(start: int, written: str = TARGET.id) -> Edge:
    return Edge(
        SOURCE,
        TARGET,
        "REFERENCES",
        f"{SOURCE.path}:{start}",
        "body",
        written,
        1,
        start + 1,
        start,
        start + len(written),
    )


def _compare(before: list[Edge], after: list[Edge], *, untouched: bool = False) -> tuple[Change, ...]:
    nodes = (SOURCE, TARGET)
    left = Graph(View(), nodes, tuple(before))
    right = Graph(View(), nodes, tuple(after))
    return groups(left, right, {SOURCE.path} if untouched else set())


def _page(changes: tuple[Change, ...], handle: str | None = None, offset: int = 0, limit: int = 50) -> dict[str, Any]:
    inputs = (changes, "head", "index", True, View())
    data = page(*inputs, offset, limit) if handle is None else detail(*inputs, handle, offset, limit)
    encoded = json.dumps({**data, "notices": []}, ensure_ascii=False, separators=(",", ":")).encode()
    assert len(encoded) + 1 <= MAX_BYTES
    return data


def test_unchanged_prerequisite_loses_resolution_before_ordinary_edits_and_moves() -> None:
    auxiliary = replace(TARGET, id="SPEC-aux")
    prerequisite = replace(_edge(3, auxiliary.id), field="depends_on", target=auxiliary)
    lost = replace(prerequisite, relation="DEPENDS_ON", target=Unresolved(auxiliary.id, "missing"))
    edited = replace(SOURCE, id="CAP-0", path="docs/edited.md")
    old = replace(_edge(10), source=edited)
    removed = replace(_edge(60), source=edited, source_rule="first")
    added = replace(_edge(50), source=edited, source_rule="second")
    moved = replace(_edge(20), source=edited)
    changes = _compare([old, prerequisite, removed], [added, lost, moved], untouched=True)
    first, *others, last = _page(changes)["groups"]
    assert first["kind"] == "lost" and first["count"] == 1
    assert first["before"]["relation"] == "REFERENCES" and first["before"]["target_path"] == auxiliary.path
    assert first["after"]["relation"] == "DEPENDS_ON" and first["after"]["reason"] == "missing"
    assert {row["kind"] for row in others} == {"added", "removed"}
    assert last["kind"] == "moved"
    (item,) = _page(changes, first["handle"])["occurrences"]
    assert item["before"]["field"] == item["after"]["field"] == "depends_on"


def test_untouched_source_matches_authored_spans_even_when_meanings_trade_places() -> None:
    first, second = _edge(2), replace(_edge(10), relation="DEPENDS_ON", field="depends_on")
    new_first, new_second = replace(first, relation=second.relation), replace(second, relation=first.relation)
    changes = _compare([second, first], [new_first, new_second], untouched=True)
    assert [change.kind for change in changes] == ["changed", "changed"]
    assert [change.pairs for change in changes] == [((second, new_second),), ((first, new_first),)]


def test_cancel_exact_evidence_before_pairing_repeated_moves_in_order() -> None:
    old = [_edge(i) for i in (10, 20, 30, 40)]
    new = [replace(old[2], occurrence="renumbered"), _edge(5), _edge(15)]
    changes = _compare(old[::-1], new)
    assert changes == _compare(old, new[::-1])
    removed, moved = changes
    assert removed.kind == "removed" and removed.pairs == ((old[3], None),)
    assert moved.kind == "moved" and moved.pairs == ((old[0], new[1]), (old[1], new[2]))
    assert _compare([old[0]], [replace(old[0], field="related")])[0].kind == "moved"


def test_same_spelling_precedes_unique_rewrite_and_ambiguous_edits_remain_unpaired() -> None:
    first, second = _edge(0, "CAP-alias"), _edge(12)
    changed = replace(_edge(3), target=replace(TARGET, path="docs/new.md"))
    rewritten = _edge(20, "CAP-other")
    changes = _compare([first, second], [changed, rewritten])
    assert {change.pairs for change in changes} == {((first, rewritten),), ((second, changed),)}
    assert {change.kind for change in changes} == {"changed"}
    rows = _page(changes)["groups"]
    alias = next(item for item in rows if item["before"]["written"] == first.written)
    assert alias["after"]["written"] == rewritten.written
    assert alias["before"]["target"] == alias["after"]["target"] == TARGET.id

    ambiguous = _compare([first, second], [rewritten])
    assert {change.pairs for change in ambiguous} == {((first, None),), ((second, None),), ((None, rewritten),)}


def test_grouping_distinguishes_physical_source_rules_fragments_and_both_sides() -> None:
    original = _edge(0)
    edges = [
        original,
        replace(_edge(10), source=replace(SOURCE, id="CAP-X")),
        replace(_edge(20), source=replace(SOURCE, path="docs/other.md")),
        replace(_edge(30), source_rule="one"),
        replace(_edge(40), fragment="two"),
        replace(_edge(50), fragment="", rule_error="invalid"),
        replace(_edge(60), relation="DEPENDS_ON"),
        _edge(70),
        _edge(80, "CAP-alias"),
    ]
    after = [replace(edge, target=Unresolved(edge.written, "missing"), relation="REFERENCES") for edge in edges]
    after[7] = replace(after[7], target=Unresolved(TARGET.id, "ambiguous"))
    changes = _compare(edges, after, untouched=True)
    assert len(changes) == len(edges) == len({row["handle"] for row in _page(changes)["groups"]})
    for other in edges[1:6]:
        assert {change.kind for change in _compare([original], [other])} == {"added", "removed"}


def test_rule_loss_and_supersession_meaning_are_independent_of_metadata_and_location() -> None:
    original = replace(_edge(1), fragment="rule")
    for reason in ("ambiguous", "missing", "invalid"):
        assert _compare([original], [replace(original, rule_error=reason)])[0].kind == "lost"
    assert _compare([original], [replace(original, target=replace(TARGET, status="draft", namespace="pkg"))]) == ()
    statement = replace(_edge(1), relation="SUPERSEDES", scope="whole", statement="Old text", statement_line=3)
    for edited in (
        replace(statement, scope="partial"),
        replace(statement, proposed=True),
        replace(statement, statement="New text"),
        replace(statement, target=replace(TARGET, id="CAP-C")),
    ):
        assert _compare([statement], [edited])[0].kind == "changed"
    assert _compare([statement], [replace(statement, statement_line=4)])[0].kind == "moved"


def test_repeated_citations_open_in_source_order_and_page_through_the_last_occurrence() -> None:
    edges = [_edge(i) for i in (80, 20, 50)]
    after = [replace(edge, target=MISSING) for edge in edges]
    changes = _compare(edges, after, untouched=True)
    data = _page(changes)
    assert data["before_id"] == "head" and data["after_id"] == "index" and data["staged"]
    assert data["history"] is False and data["namespace"] is None
    (group,) = data["groups"]
    assert group["count"] == 3 and data["total"] == 1
    handle = group["handle"]
    first = _page(changes, handle, limit=2)
    assert first["total"] == 3 and first["next"] == 2 and first["truncated"]
    last = _page(changes, handle, first["next"], 2)
    assert last["next"] is None and not last["truncated"]
    items = first["occurrences"] + last["occurrences"]
    assert [item["before"]["start"] for item in items] == [20, 50, 80]
    assert [item["after"]["column"] for item in items] == [21, 51, 81]
    assert _page(changes, handle, 3)["occurrences"] == []


def test_handle_names_its_side_and_view_and_binds_all_paired_evidence() -> None:
    before, after = [_edge(1), _edge(10)], [_edge(2), _edge(11)]
    changes = _compare(before, after)
    handles = set()
    for staged, view in (
        (True, View()),
        (False, View()),
        (True, View(history=True)),
        (False, View("api-v2", history=True)),
    ):
        (group,) = page(changes, "head", "index", staged, view, 0, 1)["groups"]
        handle = group["handle"]
        assert selection(handle) == (staged, view)
        assert detail(changes, "new", "newer", staged, view, handle, 0, 1)["total"] == 2
        handles.add(handle)
        with pytest.raises(ArgumentError) as error:
            detail((), "head", "index", staged, view, handle, 0, 1)
        assert ("--staged" in str(error.value.fix)) is staged
        assert ("--namespace api-v2" in str(error.value.fix)) is (view.namespace is not None)
    assert len(handles) == 4
    for unknown in ("c-", "c-xx-0123456789abcdef", "c-wc-0123"):
        with pytest.raises(ArgumentError):
            selection(unknown)
    handle = _page(changes)["groups"][0]["handle"]
    for changed in (
        _compare([before[0], _edge(12)], after),
        _compare(before, [after[0], _edge(12)]),
        _compare(before[:1], after[:1]),
        (),
    ):
        with pytest.raises(ArgumentError):
            _page(changed, handle, limit=1)


def test_oversized_transition_and_detail_retain_handle_and_both_source_locators() -> None:
    huge = "문" * 24000
    old = replace(_edge(1), fragment=huge, end=len(huge) + 7)
    new = replace(old, target=MISSING)
    changes = _compare([old], [new])
    data = _page(changes)
    (group,) = data["groups"]
    assert data["truncated"] and group["omitted"] and group["count"] == 1
    detail = _page(changes, group["handle"])
    assert detail["truncated"] and detail["next"] is None
    (item,) = detail["occurrences"]
    assert item["omitted"] and item["source_path"] == SOURCE.path
    locator = {"field": "body", "line": 1, "column": 2, "start": 1, "end": old.end}
    assert item["before"] == item["after"] == locator


def test_byte_limit_defers_whole_groups_and_occurrences_without_losing_replacement_text() -> None:
    statement = "문" * 12000
    edges = [
        replace(_edge(i), relation="SUPERSEDES", statement=statement, statement_line=30, fragment=fragment)
        for i, fragment in ((3, "first"), (10, "first"), (20, "second"))
    ]
    changes = _compare([], edges)
    first = _page(changes, limit=500)
    assert first["next"] == 1 and first["truncated"]
    last = _page(changes, offset=first["next"])
    assert last["next"] is None and not last["truncated"]
    assert [row["count"] for row in first["groups"] + last["groups"]] == [2, 1]
    for index in range(2):
        result = _page(changes, first["groups"][0]["handle"], index, 500)
        assert result["next"] == (1 if index == 0 else None)
        (item,) = result["occurrences"]
        assert item["before"] is None
        assert item["after"]["statement"] == statement and item["after"]["statement_line"] == 30
        assert item["after"]["start"] == edges[index].start


def test_unpageable_view_or_locator_cannot_return_a_nonadvancing_offset() -> None:
    huge = "x" * MAX_BYTES
    with pytest.raises(ArgumentError, match="view"):
        page((), "head", "index", True, View(huge), 0, 1)
    changes = _compare([], [replace(_edge(0), source=replace(SOURCE, path=huge))])
    (group,) = _page(changes)["groups"]
    with pytest.raises(ArgumentError, match="locator"):
        _page(changes, group["handle"])


@pytest.mark.parametrize("reason", ["missing", "ambiguous"])
def test_partial_repair_cannot_displace_a_genuine_loss(reason: str) -> None:
    old = replace(_edge(0), target=Unresolved(TARGET.id, reason), fragment="absent")
    repaired = replace(old, target=TARGET, rule_error="missing")
    other = replace(
        _edge(20, "UC-other"), target=replace(TARGET, id="UC-other", path="docs/other.md"), fragment="valid"
    )
    broken = replace(other, rule_error="missing")
    changes = _compare([old, other], [repaired, broken], untouched=True)
    assert _page(changes, limit=1)["groups"][0]["fragment"] == "valid"
    assert [change.kind for change in changes] == ["lost", "changed"]
