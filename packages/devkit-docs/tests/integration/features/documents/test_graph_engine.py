"""Exercise the optional native engine independently of the Cypher parser."""

from __future__ import annotations

import json
import sqlite3
import subprocess
import sys
from pathlib import Path
from typing import Any, cast

import pytest
from devkit.advisory import AdvisoryError

from devkit_docs.features.documents.models.graph import MAX_BYTES, Edge, Graph, Node, Query, Unresolved, View
from devkit_docs.features.documents.repositories import cypher

pytestmark = pytest.mark.skipif(sqlite3.sqlite_version_info < (3, 45), reason="GraphQLite requires SQLite 3.45+")


def _node(name: str) -> Node:
    return Node(name, f"{name}.md", "draft", False, "global")


@pytest.fixture
def graph() -> Graph:
    # MAT-document-graph-engines with one more edge D -> F at depth four.
    docs = {name: _node(name) for name in "ABCDEF"}
    edges = tuple(
        Edge(
            docs[a],
            docs[b],
            "DEPENDS_ON" if b == "E" else "REFERENCES",
            str(i),
            "body",
            b,
            5,
            i + 1,
            i,
            i + 1,
            fragment="rule",
        )
        for i, (a, b) in enumerate(("AB", "AB", "BC", "CA", "CD", "EA", "AE", "DF"))
    )
    return Graph(View(), tuple(docs.values()), edges)


def test_bounded_cycle_keeps_parallel_matches_and_excludes_fourth_hop(graph: Graph) -> None:
    query = Query(
        "MATCH (a:Document {id: $id})-[:REFERENCES*1..3]->(b:Document) RETURN b.id AS target ORDER BY target LIMIT 51",
        {"id": "A"},
        ("target",),
        50,
    )
    assert cypher.execute(graph, query) == {
        "columns": ["target"],
        "rows": [{"target": name} for name in "AABBCCDD"],
        "truncated": False,
    }


def test_parameterized_rule_example_and_optional_null(graph: Graph) -> None:
    query = Query(
        "MATCH (d:Document)-[r:REFERENCES]->(:Document {id: $id}) "
        "WHERE r.fragment = $rule OPTIONAL MATCH (other:Document)-[:REFERENCES]->(d) "
        "RETURN DISTINCT d.id AS direct, other.id AS indirect ORDER BY direct, indirect LIMIT 50",
        {"id": "A", "rule": "rule"},
        ("direct", "indirect"),
        50,
    )
    assert cypher.execute(graph, query)["rows"] == [
        {"direct": "C", "indirect": "B"},
        {"direct": "E", "indirect": None},
    ]


def test_three_hop_incoming_example(graph: Graph) -> None:
    query = Query(
        "MATCH (d:Document)-[:REFERENCES*1..3]->(:Document {id: $id}) "
        "RETURN DISTINCT d.id AS source ORDER BY source LIMIT 50",
        {"id": "B"},
        ("source",),
        50,
    )
    assert cypher.execute(graph, query)["rows"] == [{"source": x} for x in "ABCE"]


def test_parameter_values_preserve_type_and_cannot_change_statement() -> None:
    name = "'}) CREATE (:Document) //"
    a = _node(name)
    b = Node(name, "other.md", "accepted", True, "other")
    edge = Edge(b, Unresolved("missing", "unknown"), "REFERENCES", "occ", "body", "missing", 5, 1, 0, 7)
    graph = Graph(View(history=True), (a, b), (edge,))
    statement = (
        "MATCH (a:Document {id: $id, history: $history})-[r:REFERENCES]->(b:Unresolved) "
        "WHERE r.line = $line RETURN a.path AS doc, a.history AS old, r.line AS loc, b.written AS target LIMIT 51"
    )
    query = Query(statement, {"id": name, "history": True, "line": 5}, ("doc", "old", "loc", "target"), 50)
    (row,) = cypher.execute(graph, query)["rows"]
    assert row == {"doc": "other.md", "old": True, "loc": 5, "target": "missing"}
    assert row["old"] is True
    for value in ("5", None):
        assert cypher.execute(graph, Query(statement, {**query.params, "line": value}, query.columns, 50))["rows"] == []


@pytest.mark.parametrize(("limit", "truncated"), [(1, False), (2, True)])
def test_explicit_limit_and_cli_overflow(graph: Graph, limit: int, truncated: bool) -> None:
    query = Query(f"MATCH (d:Document) RETURN d.id AS doc ORDER BY doc LIMIT {limit}", {}, ("doc",), 1)
    assert cypher.execute(graph, query) == {"columns": ["doc"], "rows": [{"doc": "A"}], "truncated": truncated}


def test_truncate_at_utf8_record_boundary() -> None:
    graph = Graph(View(), (_node("A"), _node("한" * (MAX_BYTES // 2))), ())
    query = Query("MATCH (d:Document) RETURN d.id AS doc ORDER BY doc LIMIT 51", {}, ("doc",), 50)
    result = cypher.execute(graph, query)
    assert result == {"columns": ["doc"], "rows": [{"doc": "A"}], "truncated": True}
    assert len(json.dumps(result, ensure_ascii=False).encode()) <= MAX_BYTES


def test_refuse_text_the_native_engine_would_silently_shorten() -> None:
    graph = Graph(View(), (_node("A\0B"),), ())
    query = Query("MATCH (d:Document) RETURN d.id AS doc LIMIT 51", {}, ("doc",), 50)
    with pytest.raises(AdvisoryError, match="NUL") as caught:
        cypher.execute(graph, query)
    assert caught.value.code == "DOCS_GRAPH_ENGINE"


def test_reader_refuses_write_even_if_parser_is_bypassed(tmp_path: Path) -> None:
    import graphqlite

    path = tmp_path / "private.db"
    with graphqlite.Graph(path) as writer:
        writer.insert_graph_bulk([("A", {}, "Document")], [])
    before = path.read_bytes()
    with pytest.raises(sqlite3.Error):
        cypher._read(path, Query("CREATE (:Document)", {}, (), 1))
    assert path.read_bytes() == before
    assert cypher._read(path, Query("MATCH (d:Document) RETURN d.id AS doc LIMIT 2", {}, ("doc",), 1))["rows"] == [
        {"doc": "A"}
    ]


def test_real_engine_budget_applies_even_to_one_distinct_row(monkeypatch: pytest.MonkeyPatch) -> None:
    # 300 occurrences join into a million matches, all projecting the same document.
    nodes = tuple(_node(name) for name in "ABCD")
    edges = tuple(
        Edge(nodes[i], nodes[i + 1], "REFERENCES", f"{i}-{j}", "body", nodes[i + 1].id, 1, j + 1, j, j + 1)
        for i in range(3)
        for j in range(100)
    )
    query = Query(
        "MATCH (a:Document {id: $seed})-[:REFERENCES]->(:Document)-[:REFERENCES]->(:Document)"
        "-[:REFERENCES]->(b:Document) RETURN DISTINCT b.id AS doc ORDER BY doc LIMIT 1",
        {"seed": "A"},
        ("doc",),
        1,
    )
    monkeypatch.setattr(cypher, "TIMEOUT_SECONDS", 0.2)
    with pytest.raises(AdvisoryError) as caught:
        cypher.execute(Graph(View(), nodes, edges), query)
    assert caught.value.code == "DOCS_GRAPH_TIMEOUT"


@pytest.mark.parametrize("failure", ["timeout", "interrupt", "crash"])
def test_worker_failure_reaps_child_discards_partial_output_and_cleans_up(
    graph: Graph, monkeypatch: pytest.MonkeyPatch, failure: str
) -> None:
    start = subprocess.Popen
    children: list[subprocess.Popen[bytes]] = []
    directories: list[Path] = []

    def interrupt(*args: Any, **kwargs: Any) -> None:
        raise KeyboardInterrupt

    def launch(command: list[str], **options: Any) -> subprocess.Popen[bytes]:
        directories.append(Path(options["cwd"]))
        code = "import time; print('{}', flush=True); " + ("exit(1)" if failure == "crash" else "time.sleep(30)")
        child = cast("subprocess.Popen[bytes]", start([sys.executable, "-c", code], text=False, **options))
        children.append(child)
        if failure == "interrupt":
            monkeypatch.setattr(child, "communicate", interrupt)
        return child

    monkeypatch.setattr(cypher.subprocess, "Popen", launch)
    if failure == "timeout":
        monkeypatch.setattr(cypher, "TIMEOUT_SECONDS", 0.2)
    with pytest.raises(AdvisoryError) as caught:
        cypher.execute(graph, Query("MATCH (d:Document) RETURN d.id AS doc LIMIT 1", {}, ("doc",), 1))
    error = caught.value
    assert error.code == ("DOCS_GRAPH_ENGINE" if failure == "crash" else "DOCS_GRAPH_TIMEOUT")
    assert error.exit_code == 2 and error.fix
    assert children[0].returncode is not None
    assert not directories[0].exists()
