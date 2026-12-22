from __future__ import annotations

import pickle
from dataclasses import FrozenInstanceError, replace
from pathlib import Path
from unittest.mock import Mock

import pytest

from devkit_docs.features.documents.models import graph
from devkit_docs.features.documents.repositories import cypher
from devkit_docs.features.documents.usecases import graph as usecases


def test_public_schema_lists_scalar_properties_and_budgets() -> None:
    assert graph.LABELS == ("Document", "Unresolved", "Interaction", "ContentItem", "Step")
    assert graph.RELATIONS == ("REFERENCES", "DEPENDS_ON", "SUPERSEDES")
    assert (
        *graph.RELATIONS,
        "HAS_INTERACTION",
        "ON_ITEM",
        "SERVES",
        "TARGETS",
        "USES_CAPABILITY",
    ) == graph.ALL_RELATIONS
    assert set(graph.CONTENT_PROPERTIES) == set(graph.LABELS[2:] + graph.ALL_RELATIONS[3:])
    assert graph.DOCUMENT_PROPERTIES == ("id", "path", "status", "history", "namespace")
    assert graph.UNRESOLVED_PROPERTIES == ("written", "reason")
    assert graph.EDGE_PROPERTIES == (
        "occurrence",
        "field",
        "written",
        "line",
        "column",
        "start",
        "end",
        "source_rule",
        "fragment",
        "rule_error",
        "scope",
        "statement",
        "statement_line",
        "proposed",
    )
    assert (graph.DEFAULT_LIMIT, graph.MAX_LIMIT, graph.MAX_HOPS) == (50, 500, 3)
    assert (graph.MAX_INPUT_BYTES, graph.MAX_BYTES, graph.TIMEOUT_SECONDS) == (8192, 65536, 10)


def test_graph_keeps_collisions_and_repeated_evidence_distinct() -> None:
    source = graph.Node("CAP-A-x", "docs/global.md", "active", False, "global")
    other = replace(source, path="docs/packages/pkg/other.md", namespace="pkg")
    target = graph.Node("CAP-B-y", "docs/target.md", "active", False, "global")
    first = graph.Edge(
        source,
        target,
        "REFERENCES",
        "one",
        "body",
        "CAP-B-old",
        3,
        2,
        20,
        29,
        source_rule="example",
        fragment="invalid",
        rule_error="missing",
    )
    second = replace(first, occurrence="two", column=22, start=40, end=49)
    unresolved = graph.Unresolved("CAP-A-x", "ambiguous")
    third = graph.Edge(target, unresolved, "REFERENCES", "three", "body", "CAP-A-x", 5, 2, 50, 57)
    projection = graph.Graph(graph.View(), (source, other, target), (first, second, third))

    assert projection.view == graph.View(namespace=None, history=False)
    assert len(set(projection.nodes)) == len(set(projection.edges)) == 3
    assert first.target == target and first.rule_error == "missing"
    assert third.target != graph.Unresolved("CAP-A-x", "missing")
    assert third.rule_error is None


def test_query_preserves_scalar_bindings_across_processes_and_caller_mutation() -> None:
    params: dict[str, graph.Scalar] = {"id": "007", "history": False}
    statement = "MATCH (d:Document {id: $id}) WHERE d.history = $history RETURN d.id AS name"
    query = graph.Query(statement, params, ("name",), 5)
    params["id"] = 7
    query.params.clear()

    restored = pickle.loads(pickle.dumps(query))
    assert restored == query
    assert restored.params["id"] == "007"
    assert restored.params["history"] is False
    with pytest.raises(FrozenInstanceError):
        delattr(query, "statement")


def test_document_query_does_not_capture_content(monkeypatch: pytest.MonkeyPatch) -> None:
    root = Path("project")
    view = graph.View()
    index = usecases.DocumentIndex(root)
    projected = graph.Graph(view, (), ())
    capture = Mock(side_effect=AssertionError("unexpected interaction read"))
    execute = Mock(return_value={"rows": []})
    monkeypatch.setattr(usecases, "capture_index", capture)
    monkeypatch.setattr(usecases, "read_index", lambda root: index)
    monkeypatch.setattr(usecases, "project", lambda index, view: projected)
    monkeypatch.setattr(cypher, "execute", execute)
    result, notices = usecases.GraphQueryUseCase().execute(root, view, "MATCH (d:Document) RETURN d.id AS doc", "{}", 5)
    assert result == {"rows": []} and not notices
    assert execute.call_args.args[0] is projected
    assert not execute.call_args.args[1].content
    capture.assert_not_called()
