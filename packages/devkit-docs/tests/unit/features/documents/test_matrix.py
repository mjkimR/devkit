from __future__ import annotations

import json
from dataclasses import asdict, replace

import pytest
from devkit_core.base.errors import ArgumentError

from devkit_docs.features.documents.models.content import Binding, Occurrence
from devkit_docs.features.documents.models.graph import MAX_BYTES, View
from devkit_docs.features.documents.services.matrix import detail, matrix

VIEW = View()
STEP = Binding("UC-old", "UC-read", "read.md", "5", line=8, text="5. Read")
CAP = Binding("CAP-A-read", "CAP-A-read", "cap.md", fragment="read")
ROW = Occurrence(
    source="UX-list",
    path="list.md",
    line=4,
    start=60,
    end=100,
    occurrence="one",
    cells=("Open", "UC-old 5", "ready", "loading", "UX-file", "CAP-A-read#read", "Path"),
    trigger="Open",
    item=Binding("", reason="absent"),
    steps=(STEP,),
    global_reason=None,
    target=Binding("UX-file", "UX-file", "file.md"),
    capabilities=(CAP,),
)
REPEAT = replace(ROW, occurrence="two", line=6, start=180, end=220, cells=(*ROW.cells[:-1], "Selected file"))


@pytest.mark.parametrize("name", ["element-action", "step-element"])
def test_incoming_routes_group_before_paging_and_expand_in_source_order(name: str) -> None:
    other = replace(ROW, source="UX-more", path="more.md", occurrence="other")
    hidden = replace(ROW, target=replace(ROW.target, path="other.md"))
    rows = (other, hidden, REPEAT, ROW, ROW)
    first = matrix(VIEW, rows, "UX-file", "file.md", "in", name, 0, 1)
    assert first["total"] == 2 and first["truncated"] and first["next"] == 1
    route = first["routes"][0]
    assert route["source"] == "UX-list" and route["count"] == 2
    assert route["steps"] == "UC-read 5" and route["item"] == "absent"
    assert route["trigger"] == "Open" and route["target"] == "UX-file"
    second = matrix(VIEW, rows, "UX-file", "file.md", "in", name, first["next"], 1)
    assert second["routes"][0]["source"] == "UX-more" and second["next"] is None
    handle = route["handle"]
    assert handle.startswith("m-")
    evidence = detail(VIEW, tuple(reversed(rows)), handle, 0, 1)
    assert evidence["occurrences"] == [asdict(ROW)] and evidence["next"] == 1
    assert (evidence["direction"], evidence["matrix"], evidence["seed"]) == ("in", name, "UX-file")
    last = detail(VIEW, rows, handle, evidence["next"], 1)
    assert last["occurrences"] == [asdict(REPEAT)] and last["next"] is None and not last["truncated"]
    with pytest.raises(ArgumentError):
        detail(VIEW, (ROW,), handle, 0, 1)


def test_each_distinct_step_and_each_gap_has_its_own_coordinate() -> None:
    alias = replace(STEP, written="UC-read")
    failed = Binding("UC-missing", key="1", reason="missing")
    mixed = replace(ROW, steps=(STEP, alias, replace(STEP, key="2a"), failed, failed))
    rows = (
        mixed,
        replace(ROW, occurrence="empty", steps=()),
        replace(ROW, occurrence="global", steps=(), global_reason="Help"),
        replace(ROW, occurrence="other", path="other.md"),
    )
    page = matrix(VIEW, rows, ROW.source, ROW.path, "out", "step-element", 0, 10)
    routes = page["routes"]
    assert [r["coordinate"] for r in routes] == ["UC-read 2a", "UC-read 5", "absent", "global", "unresolved"]
    assert all(route["count"] == 1 for route in routes)
    assert len({r["handle"] for r in routes}) == 5
    assert routes[3]["steps"] == "global: Help"
    assert routes[4]["steps"] == "UC-missing 1 (missing), UC-read 2a, UC-read 5"
    assert detail(VIEW, rows, routes[4]["handle"], 0, 10)["occurrences"] == [asdict(mixed)]


def test_element_action_keeps_distinct_route_facts_and_citation_errors() -> None:
    rows = (
        ROW,
        replace(ROW, item=Binding("files", key="files", reason="ambiguous")),
        replace(ROW, item=Binding("files", ROW.source, ROW.path, "files")),
        replace(ROW, steps=(replace(STEP, key="1"),)),
        replace(ROW, cells=(*ROW.cells[:3], "failed", *ROW.cells[4:])),
        replace(ROW, target=Binding("close", reason="terminal")),
        replace(ROW, target=Binding("-", reason="absent")),
        replace(ROW, target=Binding("UX-file", reason="missing")),
        replace(ROW, capabilities=(replace(CAP, fragment="other"),)),
        replace(ROW, capabilities=(replace(CAP, rule_error="missing"),)),
        replace(ROW, capabilities=(replace(CAP, fragment=""),)),
        replace(ROW, capabilities=(replace(CAP, fragment=None),)),
    )
    rows = tuple(replace(row, occurrence=str(i)) for i, row in enumerate(rows))
    listing = matrix(VIEW, rows, ROW.source, ROW.path, "out", "element-action", 0, 50)
    assert listing["total"] == len(rows)
    assert {route["item"] for route in listing["routes"]} == {"files", "files (ambiguous)", "absent"}
    assert {route["target"] for route in listing["routes"]} == {
        "UX-file",
        "UX-file (missing)",
        "close (terminal)",
        "absent",
    }
    assert {route["capabilities"] for route in listing["routes"]} == {
        "CAP-A-read#read",
        "CAP-A-read#read (missing)",
        "CAP-A-read#other",
        "CAP-A-read#",
        "CAP-A-read",
    }


def test_handle_binds_view_matrix_direction_and_complete_evidence() -> None:
    keyed = replace(ROW, item=Binding("files", ROW.source, ROW.path, "files", line=2, text="Files"))
    rows = (keyed, REPEAT)
    listing = matrix(VIEW, rows, ROW.source, ROW.path, "out", "element-action", 0, 10)
    handle = next(route["handle"] for route in listing["routes"] if route["item"] == "files")
    for view in (View("app"), View(history=True)):
        with pytest.raises(ArgumentError):
            detail(view, rows, handle, 0, 1)
    for changed in (
        replace(keyed, item=replace(keyed.item, line=3)),
        replace(keyed, steps=(replace(STEP, text="5. Edited"),)),
        replace(keyed, cells=(*ROW.cells[:-1], "Edited")),
        replace(keyed, start=45),
        replace(keyed, path="moved.md"),
        replace(keyed, target=replace(keyed.target, path="moved.md")),
    ):
        with pytest.raises(ArgumentError):
            detail(VIEW, (changed, REPEAT), handle, 0, 1)
    for stale in ("m-", handle.replace("m-eo-", "m-so-"), handle.replace("m-eo-", "m-ei-")):
        with pytest.raises(ArgumentError):
            detail(VIEW, rows, stale, 0, 1)


def test_byte_budget_advances_over_oversized_records_and_pages_whole_routes() -> None:
    large = "字" * MAX_BYTES
    row = replace(ROW, trigger=large, cells=(large, *ROW.cells[1:]))
    listing = matrix(VIEW, (row,), ROW.source, ROW.path, "out", "element-action", 0, 5)
    route = listing["routes"][0]
    assert route["count"] == 1 and route["omitted"] and listing["truncated"]
    evidence = detail(VIEW, (row,), route["handle"], 0, 5)
    assert evidence["occurrences"] == [{"omitted": True, "path": ROW.path, "line": 4, "start": 60, "end": 100}]
    assert evidence["truncated"] and evidence["next"] is None
    rows = tuple(replace(ROW, trigger=str(i) + large[:12000], occurrence=str(i)) for i in range(2))
    page = matrix(VIEW, rows, ROW.source, ROW.path, "out", "element-action", 0, 5)
    assert page["next"] == 1 and page["routes"][0]["trigger"] == rows[0].trigger
    assert len(json.dumps(page, ensure_ascii=False).encode()) <= MAX_BYTES


def test_detail_budget_breaks_between_complete_rows_and_resumes_at_next_offset() -> None:
    rows = tuple(replace(row, cells=(*row.cells[:-1], "字" * 12000)) for row in (ROW, REPEAT))
    listing = matrix(VIEW, rows, ROW.source, ROW.path, "out", "element-action", 0, 1)
    handle = listing["routes"][0]["handle"]
    page = detail(VIEW, rows, handle, 0, 2)
    assert page["next"] == 1 and page["occurrences"] == [asdict(rows[0])]
    resumed = detail(VIEW, rows, handle, page["next"], 2)
    assert resumed["next"] is None and resumed["occurrences"] == [asdict(rows[1])]
