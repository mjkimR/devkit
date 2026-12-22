"""Run MAT-document-content-graph against the isolated Cypher reader."""

from __future__ import annotations

import json
import sqlite3
from dataclasses import replace

import pytest
from devkit.advisory import AdvisoryError

from devkit_docs.features.documents.models.content import Binding, Occurrence
from devkit_docs.features.documents.models.graph import Graph, Node, View
from devkit_docs.features.documents.repositories.cypher import execute
from devkit_docs.features.documents.services.cypher import parse

pytestmark = pytest.mark.skipif(sqlite3.sqlite_version_info < (3, 45), reason="GraphQLite requires SQLite 3.45+")


def _node(name: str) -> Node:
    return Node(name, f"{name}.md", "active", False, "global")


_BROWSE = _node("UX-browse-formal-documents")
_RELATIONS = _node("UX-formal-document-relations")
_TARGET = _node("UX-read-supporting-artifact")
_UC = _node("UC-read-formal-document")
_CAP = _node("CAP-VIEW-repository-viewer")
_GRAPH = Graph(View(), (_BROWSE, _RELATIONS, _TARGET, _UC, _CAP), ())
_ACTION = "Open supporting file"


def _row(owner: Node, line: int, feedback: str) -> Occurrence:
    return Occurrence(
        source=owner.id,
        path=owner.path,
        line=line,
        start=500,
        end=650,
        occurrence=f"{owner.path}-{line}",
        cells=(_ACTION, f"{_UC.id} 5", "populated", "loading", _TARGET.id, _CAP.id, feedback),
        trigger=_ACTION,
        item=Binding("", reason="absent"),
        steps=(Binding(_UC.id, _UC.id, _UC.path, "5", line=23, text="5. Choose file."),),
        global_reason=None,
        target=Binding(_TARGET.id, _TARGET.id, _TARGET.path),
        capabilities=(Binding(_CAP.id, _CAP.id, _CAP.path),),
    )


_FIRST = _row(_BROWSE, 57, "Path/source context")
_SECOND = _row(_RELATIONS, 49, "Parent-relative path and selected source retained")
_QUERY = """MATCH (i:Interaction)-[:TARGETS]->(:Document {id: $id})
OPTIONAL MATCH (i)-[:SERVES]->(s:Step)
RETURN i.source AS element, i.occurrence AS row_id, i.trigger AS action,
       s.key AS step_key, i.feedback AS feedback ORDER BY element, row_id"""


@pytest.mark.parametrize("keyed", [False, True])
def test_incoming_rows_share_a_step_and_retain_optional_item(keyed: bool) -> None:
    statement = _QUERY
    first = _FIRST
    if keyed:
        statement = statement.replace("RETURN", "OPTIONAL MATCH (i)-[:ON_ITEM]->(c:ContentItem) RETURN c.key AS item,")
        first = replace(
            first,
            cells=(_ACTION + " {item:files}", *first.cells[1:]),
            item=Binding("files", first.source, first.path, "files", line=12, text="Supporting links"),
        )
    rows = (first, _SECOND)
    query = parse(statement, json.dumps({"id": _TARGET.id}), 50)
    assert execute(_GRAPH, query, rows)["rows"] == [
        {
            "element": row.source,
            "row_id": row.occurrence,
            "action": _ACTION,
            "step_key": "5",
            "feedback": row.cells[6],
            **({"item": row.item.key} if keyed else {}),
        }
        for row in rows
    ]
    steps = parse("MATCH (s:Step) RETURN s.id AS doc, s.path AS path, s.line AS line", "{}", 50)
    assert execute(_GRAPH, steps, rows)["rows"] == [{"doc": _UC.id, "path": _UC.path, "line": 23}]


def test_parallel_capability_citations_keep_fragments_and_rule_errors() -> None:
    missing = replace(_FIRST.capabilities[0], written="CAP-VIEW-old", fragment="supporting-reads", rule_error="missing")
    valid = replace(_FIRST.capabilities[0], fragment="bytes-and-formats")
    row = replace(_FIRST, capabilities=(missing, valid))
    query = parse(
        "MATCH (d:Document)-[h:HAS_INTERACTION]->(i:Interaction)-[c:USES_CAPABILITY]->(cap:Document) "
        "RETURN d.path AS owner, h.occurrence AS row_id, i.from AS origin, i.to AS dest, "
        "i.start AS left_pos, i.end AS right_pos, cap.path AS path, c.written AS spelling, "
        "c.fragment AS fragment, c.rule_error AS error ORDER BY fragment",
        "{}",
        50,
    )
    assert execute(_GRAPH, query, (row,))["rows"] == [
        {
            "owner": row.path,
            "row_id": row.occurrence,
            "origin": "populated",
            "dest": "loading",
            "left_pos": 500,
            "right_pos": 650,
            "path": _CAP.path,
            "spelling": link.written,
            "fragment": link.fragment,
            "error": link.rule_error,
        }
        for link in (valid, missing)
    ]


def test_failed_bindings_remain_on_the_occurrence_without_links() -> None:
    row = replace(
        _FIRST,
        steps=(replace(_FIRST.steps[0], reason="ambiguous"),),
        target=Binding(_UC.id, _UC.id, _UC.path, reason="wrong-kind"),
        capabilities=(),
    )
    query = parse(
        "MATCH (i:Interaction) OPTIONAL MATCH (i)-[:SERVES]->(s:Step) OPTIONAL MATCH (i)-[:TARGETS]->(t:Document) "
        "RETURN i.item_reason AS item, i.step_reason AS step, i.target_reason AS target, "
        "i.capability_reason AS cap, s.key AS k, t.id AS doc",
        "{}",
        1,
    )
    assert execute(_GRAPH, query, (row,))["rows"] == [
        {"item": "absent", "step": "ambiguous", "target": "wrong-kind", "cap": "absent", "k": None, "doc": None}
    ]


def test_document_reads_ignore_content_even_with_unrepresentable_cells() -> None:
    rows = (_row(_BROWSE, 57, "not\x00representable"),)
    plain = parse("MATCH (d:Document) RETURN d.id AS doc", "{}", 50)
    assert len(execute(_GRAPH, plain, rows)["rows"]) == len(_GRAPH.nodes)
    with pytest.raises(AdvisoryError, match="NUL"):
        execute(_GRAPH, parse(_QUERY, json.dumps({"id": _TARGET.id}), 50), rows)


def test_partial_binding_reasons_stay_attached_to_the_failed_reference() -> None:
    row = replace(
        _FIRST,
        steps=(*_FIRST.steps, Binding("UC-old", key="5a", reason="missing")),
        capabilities=(*_FIRST.capabilities, Binding("CAP-X-old", fragment="read", reason="ambiguous")),
    )
    query = parse(
        "MATCH (i:Interaction)-[e:SERVES]->(s:Step) "
        "RETURN i.step_reason AS steps, i.capability_reason AS caps, e.written AS spelling, s.key AS k",
        "{}",
        50,
    )
    assert execute(_GRAPH, query, (row,))["rows"] == [
        {"steps": "UC-old 5a: missing", "caps": "CAP-X-old#read: ambiguous", "spelling": _UC.id, "k": "5"}
    ]
