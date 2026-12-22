"""Check the full read subset without an engine or workspace."""

from __future__ import annotations

import json

import pytest
from devkit_core.base.errors import ArgumentError

from devkit_docs.features.documents.models.graph import (
    ALL_RELATIONS,
    CONTENT_PROPERTIES,
    MAX_INPUT_BYTES,
    MAX_LIMIT,
    Query,
)
from devkit_docs.features.documents.services.cypher import parse

_DIRECT = """MATCH (d:Document)-[r:REFERENCES]->(:Document {id: $id})
WHERE r.fragment = $rule
OPTIONAL MATCH (other:Document)-[:REFERENCES]->(d)
RETURN DISTINCT d.id AS direct, other.id AS indirect
ORDER BY direct, indirect
LIMIT 50"""
_BOUNDED = """MATCH (d:Document)-[:REFERENCES*1..3]->(:Document {id: $id})
RETURN DISTINCT d.id AS source
ORDER BY source
LIMIT 50"""
_SIMPLE = "MATCH (d:Document) RETURN d.id AS doc"


def test_approved_examples_preserve_bindings_order_and_limits() -> None:
    params = {"id": "CAP-DOCS-document-model", "rule": "outcome-traces"}
    assert parse(_DIRECT, json.dumps(params), 50) == Query(
        _DIRECT, {"id": params["id"], "rule": params["rule"]}, ("direct", "indirect"), 50
    )
    assert parse(_BOUNDED, json.dumps({"id": params["id"]}), 50) == Query(
        _BOUNDED, {"id": params["id"]}, ("source",), 50
    )


def test_typed_values_are_never_substituted_into_the_statement() -> None:
    statement = (
        "MATCH (a:Document {id: $id, history: $history})<-[e:DEPENDS_ON]-(b:Document)"
        "-[r:SUPERSEDES]->(c:Document)-[:REFERENCES]->(u:Unresolved) "
        "WHERE e.line = $line AND r.fragment = $fragment AND r.column = $column AND c.id = $id "
        "RETURN e.field AS field, u.written AS written, r.proposed AS proposed ORDER BY field DESC, written ASC"
    )
    params = {"id": "'; DELETE d //", "history": False, "line": 1, "fragment": None, "column": 2.5}
    query = parse(statement, json.dumps(params), 10)
    assert query.statement == f"{statement} LIMIT 11"
    assert query.columns == ("field", "written", "proposed")
    assert query.params == params
    assert query.params["history"] is False


@pytest.mark.parametrize(("suffix", "fetch"), [("", 11), (" LIMIT 1", 1), (" limit 11", 11), (" LIMIT 9999 ", 11)])
def test_fetches_one_extra_row_only_when_requested(suffix: str, fetch: int) -> None:
    assert parse(_SIMPLE + suffix, "{}", 10) == Query(f"{_SIMPLE} LIMIT {fetch}", {}, ("doc",), 10)


@pytest.mark.parametrize(
    "statement",
    [
        "",
        "CREATE (d:Document)",
        "CALL db.labels() YIELD label RETURN label",
        "LOAD CSV FROM 'file:///tmp/input' AS row RETURN row",
        "LOAD CSV FROM 'https://example.com' AS row RETURN row",
        "SELECT load_extension('unsafe')",
        "MATCH (d:Document) DELETE d RETURN d.id AS doc",
        "MATCH (d:Document) SET d.id = 1 RETURN d.id AS doc",
        "MATCH (d:Document) RETURN readfile(d.path) AS data",
        "MATCH (d:Document) RETURN d AS doc",
        "MATCH (d:Document) RETURN d.id",
        "MATCH (d:Document) RETURN d.id AS",
        "MATCH (d:Document) RETURN d.id AS LIMIT",
        "MATCH (d:Document) RETURN d.id AS doc, d.path AS doc",
        "MATCH (d:Document) RETURN unknown.id AS doc",
        "MATCH (d:Document) RETURN d.reason AS doc",
        "MATCH (d:Unresolved) RETURN d.id AS doc",
        "MATCH (d) RETURN d.id AS doc",
        "MATCH (d:Unknown) RETURN d.id AS doc",
        "MATCH (d:Document)-[e:REFERENCES]->(d:Unresolved) RETURN d.id AS doc",
        "MATCH (d:Document)-[e:REFERENCES]->(e) RETURN d.id AS doc",
        "MATCH (d:Document)-[e:REFERENCES]->(d) RETURN e.source AS doc",
        "MATCH (d:Document)-[:OTHER]->(d) RETURN d.id AS doc",
        "MATCH (d:Document)-[:REFERENCES]-(d) RETURN d.id AS doc",
        "MATCH (d:Document)<-[:REFERENCES]->(d) RETURN d.id AS doc",
        "MATCH (d:Document)--[:REFERENCES]->(d) RETURN d.id AS doc",
        "MATCH (d:Document)- -[:REFERENCES]->(d) RETURN d.id AS doc",
        "MATCH (d:Document) WHERE d.id = 'string' RETURN d.id AS doc",
        "MATCH (d:Document) WHERE d.id = d.path RETURN d.id AS doc",
        "MATCH (d:Document {id: 12}) RETURN d.id AS doc",
        "MATCH (d:Document) OPTIONAL MATCH (d) RETURN d.id AS doc",
        "MATCH (d:Document) OPTIONAL MATCH (a:Document)-[:REFERENCES]->(b:Document) RETURN d.id AS doc",
        _SIMPLE + " ORDER BY unknown",
        _SIMPLE + " ORDER BY doc,",
        _SIMPLE + " LIMIT 0",
        _SIMPLE + " LIMIT -1",
        _SIMPLE + " LIMIT 1.5",
        _SIMPLE + " LIMIT 1 LIMIT 2",
        _SIMPLE + " LIMIT 1; CREATE (n)",
        _SIMPLE + "; " + _SIMPLE,
        _SIMPLE + " UNION " + _SIMPLE,
        _SIMPLE + " // comment",
        _SIMPLE + " /* comment */",
        _SIMPLE + "\x00",
    ],
)
def test_rejects_unsupported_syntax_and_unpublished_properties(statement: str) -> None:
    with pytest.raises(ArgumentError):
        parse(statement, "{}", 50)


@pytest.mark.parametrize("bounds", ["*", "*0..1", "*1..0", "*1..4", "*2..1", "*1..", "*..2", "*-1..2", "*1.5..2"])
def test_requires_positive_finite_ordered_bounds(bounds: str) -> None:
    with pytest.raises(ArgumentError):
        parse(_BOUNDED.replace("*1..3", bounds), '{"id":"test"}', 50)


@pytest.mark.parametrize("bounds", ["*$min..2", "*1..$min"])
def test_rejects_bound_parameters_for_length(bounds: str) -> None:
    with pytest.raises(ArgumentError):
        parse(_BOUNDED.replace("*1..3", bounds), '{"id":"test","min":1}', 50)


def test_sums_maximum_depth_over_fixed_and_optional_patterns() -> None:
    prefix = "MATCH (d:Document)-[:SUPERSEDES]->(a:Document)-[:DEPENDS_ON]->(b:Document) "
    optional = "OPTIONAL MATCH (b)-[:REFERENCES*1..2]->(c:Document) RETURN c.id AS doc"
    with pytest.raises(ArgumentError, match="3 hops"):
        parse(prefix + optional, "{}", 50)


@pytest.mark.parametrize(
    "params",
    [
        "null",
        "[1]",
        "invalid",
        "{}",
        '{"id":1,"unused":2}',
        '{"id":1,"id":2}',
        '{"id":[]}',
        '{"id":{}}',
        '{"id":NaN}',
        '{"id":1e999}',
        r'{"id":"\ud800"}',
        "[" * 2000 + "]" * 2000,
    ],
)
def test_requires_exact_scalar_json_bindings(params: str) -> None:
    with pytest.raises(ArgumentError):
        parse(_BOUNDED, params, 50)


def test_rejects_strings_the_engine_would_truncate() -> None:
    with pytest.raises(ArgumentError, match="NUL"):
        parse(_BOUNDED, r'{"id":"A\u0000b"}', 50)


def test_per_input_utf8_limits_apply_before_execution() -> None:
    exact = _SIMPLE.ljust(MAX_INPUT_BYTES)
    assert parse(exact, "{}".ljust(MAX_INPUT_BYTES), MAX_LIMIT).statement == f"{_SIMPLE} LIMIT {MAX_LIMIT + 1}"
    with pytest.raises(ArgumentError, match="statement exceeds"):
        parse(exact + " ", "{}", 50)
    with pytest.raises(ArgumentError, match="--params exceeds"):
        parse(_BOUNDED, '{"id":"' + "é" * (MAX_INPUT_BYTES // 2) + '"}', 50)


@pytest.mark.parametrize("limit", [0, -1, MAX_LIMIT + 1])
def test_rejects_invalid_cli_limits(limit: int) -> None:
    with pytest.raises(ArgumentError, match="--limit"):
        parse(_SIMPLE, "{}", limit)


def test_content_load_depends_only_on_labels_and_relationship_types() -> None:
    statement = "MATCH (Step:Document {id: $TARGETS}) RETURN Step.id AS Interaction"
    assert not parse(statement, '{"TARGETS":"ContentItem"}', 1).content
    assert parse("MATCH (i:Interaction) RETURN i.feedback AS result", "{}", 1).content
    assert parse("MATCH (d:Document)-[:TARGETS]->(d) RETURN d.id AS result", "{}", 1).content


@pytest.mark.parametrize(("kind", "properties"), CONTENT_PROPERTIES.items())
def test_content_vocabulary_matches_schema(kind: str, properties: tuple[str, ...]) -> None:
    pattern = f"(x:{kind})"
    if kind in ALL_RELATIONS:
        pattern = f"(:Document)-[x:{kind}]->(:Interaction)"
    columns = ", ".join(f"x.{prop} AS a{i}" for i, prop in enumerate(properties))
    assert parse(f"MATCH {pattern} RETURN {columns}", "{}", 1).content


@pytest.mark.parametrize(
    "statement",
    [
        "MATCH (s:Step)-[:SERVES]->(s:ContentItem) RETURN s.id AS result",
        "MATCH (i:Interaction)-[s:SERVES]->(s) RETURN i.source AS result",
        "MATCH (i:Interaction)-[s:SERVES]->(:Step) RETURN s.fragment AS result",
        "MATCH (i:Interaction)-[s:USES_CAPABILITY]->(:Document) RETURN s.statement AS result",
        "MATCH (i:Interaction {key: $k}) RETURN i.source AS result",
        "MATCH (i:Interaction)-[:TARGETS]->(:Document) OPTIONAL MATCH (i)-[:SERVES]->(:Step) "
        "OPTIONAL MATCH (i)-[:ON_ITEM]->(:ContentItem) OPTIONAL MATCH (i)-[:USES_CAPABILITY]->(:Document) "
        "RETURN i.source AS result",
    ],
)
def test_content_validation_enforces_variable_types_properties_and_hops(statement: str) -> None:
    with pytest.raises(ArgumentError):
        parse(statement, '{"k":"value"}' if "$k" in statement else "{}", 1)
