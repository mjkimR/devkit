from __future__ import annotations

from collections import Counter
from pathlib import Path

import pytest
from docs_support.types import Write

from devkit_docs.features.documents import DocumentIndex
from devkit_docs.features.documents.models.graph import Edge, Graph, Node, Unresolved, View
from devkit_docs.features.documents.usecases.browse import ReferenceDocumentsUseCase
from devkit_docs.features.documents.usecases.graph import project
from devkit_docs.features.documents.usecases.supersession import SupersessionDocumentsUseCase


def _doc(document_id: str, body: str = "", **fields: str) -> str:
    header = "".join(f"{key}: {value}\n" for key, value in fields.items())
    return f"---\nid: {document_id}\n{header}---\n{body}"


def test_resolve_collisions_before_namespace_and_history_filters(workspace: Path, write: Write) -> None:
    write(
        ".devkit/config.toml",
        '[[tool.docs.namespaces]]\nname = "api"\npath = "api"\n[[tool.docs.namespaces]]\nname = "web"\npath = "web"\n',
    )
    for name in ("api", "web"):
        write(f"docs/packages/{name}/same.md", _doc("UC-same", "`UC-source`"))
        write(f"docs/packages/{name}/own.md", _doc(f"UC-{name}", aliases="[UC-shared]"))
    write("docs/packages/api/local.md", _doc("UC-local", aliases="[UC-web]"))
    write(
        "docs/source.md",
        _doc("UC-source", "`UC-same` `UC-shared` `UC-web` `UC-missing` `SPEC-old` `SPEC-shared`"),
    )
    write(
        "specs/2026-11/20261101-old/spec.md",
        _doc("SPEC-old", "`UC-source`", status="completed", aliases="[SPEC-shared]"),
    )
    write("specs/2026-11/20261102-new/spec.md", _doc("SPEC-new", aliases="[SPEC-shared]", namespace="api"))
    index = DocumentIndex.load(workspace)
    current = project(index, View())
    assert {node.namespace for node in current.nodes} == {"global", "api", "web"}
    assert {e.source.path for e in current.edges if e.written == "UC-source"} == {
        "docs/packages/api/same.md",
        "docs/packages/web/same.md",
    }
    assert len({e.occurrence for e in current.edges}) == len(current.edges)
    assert all(e.written != "SPEC-old" for e in current.edges)
    selected = project(index, View(namespace="api"))
    assert {n.id for n in selected.nodes} == {"UC-source", "UC-api", "UC-same", "UC-local", "SPEC-new"}
    assert [e.target for e in selected.edges if e.source.id == "UC-source"] == [
        Unresolved("UC-same", "ambiguous"),
        Unresolved("UC-shared", "ambiguous"),
        Unresolved("UC-missing", "missing"),
        Unresolved("SPEC-shared", "ambiguous"),
    ]
    assert set(selected.edges) <= set(current.edges)
    full = project(index, View(history=True))
    old = next(n for n in full.nodes if n.id == "SPEC-old")
    assert old.history
    assert any(e.target == old for e in full.edges)
    assert any(e.source == old for e in full.edges)
    web = next(n for n in full.nodes if n.id == "UC-web")
    assert [e.target for e in full.edges if e.written == "UC-web"] == [web]


def test_rule_extent_spelling_and_failures_keep_exact_spans(workspace: Path, write: Write) -> None:
    write(
        "docs/target.md",
        _doc("CAP-X-target", "1. **Valid**\n2. **Twice**\n3. **Twice**\n", aliases="[CAP-X-old]"),
    )
    text = _doc(
        "CAP-X-source",
        "1. **Link** {#source-rule}:\n"
        "   π `CAP-X-old#valid` [CAP-X-old#valid]\n"
        "   `CAP-X-target#gone` `CAP-X-target#twice` `CAP-X-target#Bad` `CAP-X-target#`\n"
        "## More\n"
        "`CAP-X-absent#Bad`",
    )
    write("docs/source.md", text)
    graph = project(DocumentIndex.load(workspace), View())
    first, second, *others = graph.edges
    assert first.source_rule == second.source_rule == "source-rule"
    assert first.fragment == second.fragment == "valid"
    assert first.written == second.written == "CAP-X-old"
    assert first.rule_error is second.rule_error is None
    assert first.line == second.line == 5
    assert first.column < second.column and first.occurrence != second.occurrence
    for edge in graph.edges:
        assert text[edge.start : edge.end] == f"{edge.written}#{edge.fragment}"
        assert edge.start == sum(map(len, text.splitlines(keepends=True)[: edge.line - 1])) + edge.column - 1
    target = next(n for n in graph.nodes if n.id == "CAP-X-target")
    assert all(edge.target == target for edge in graph.edges[:-1])
    assert [e.rule_error for e in others] == ["missing", "ambiguous", "invalid", "invalid", None]
    assert others[-1].target == Unresolved("CAP-X-absent", "missing")
    assert others[-1].source_rule is None


def test_only_prerequisites_are_dependencies(workspace: Path, write: Write) -> None:
    write("docs/work/roadmap/MS-a.md", _doc("MS-a", depends_on="[PROP-a, MS-missing]"))
    write("docs/work/proposals/PROP-a/proposal.md", _doc("PROP-a", depends_on="[MS-a, PROP-target, SPEC-missing]"))
    write("docs/work/proposals/PROP-a/target-docs.md", _doc("PROP-target"))
    graph = project(DocumentIndex.load(workspace), View())
    assert {e.written for e in graph.edges if e.relation == "REFERENCES"} == {"MS-a", "PROP-a", "PROP-target"}
    assert {e.target for e in graph.edges if e.relation == "DEPENDS_ON"} == {
        Unresolved("MS-missing", "missing"),
        Unresolved("SPEC-missing", "missing"),
    }


@pytest.fixture
def history(workspace: Path, write: Write) -> Graph:
    write("docs/work/roadmap/MS-base.md", _doc("MS-base", status="done"))
    write("docs/work/roadmap/MS-next.md", _doc("MS-next", "`MS-base`", depends_on="[MS-base]", proposals="[PROP-next]"))
    write("specs/2026-11/20261101-old/spec.md", _doc("SPEC-old", status="completed"))
    write(
        "docs/work/proposals/PROP-next/proposal.md",
        _doc("PROP-next", "`SPEC-old`", depends_on="[SPEC-old]", decomposed_from="PROP-parent"),
    )
    write(
        "specs/2026-11/20261102-new/spec.md",
        _doc("SPEC-new", "`UC-missing`", depends_on="[PROP-next]", proposal="PROP-origin", supersedes="PROP-old"),
    )
    write("docs/target.md", _doc("CAP-X-target", "1. **Rule**", aliases="[CAP-X-old]"))
    write("docs/source.md", _doc("UC-source", "`CAP-X-target` `CAP-X-old#rule` `CAP-X-old#rule`"))
    write("docs/direction/decisions/a.md", _doc("ADR-a", aliases="[ADR-old]", status="accepted"))
    write("docs/direction/decisions/b.md", _doc("ADR-b", status="superseded", superseded_by="ADR-alias"))
    write(
        "docs/direction/decisions/new.md",
        _doc(
            "ADR-new",
            "Superseded in part by `ADR-a`: pointer.\nSupersedes in part `ADR-a`: **only**\n  the first clause.\n",
            title="Décision",
            aliases="[ADR-alias]",
            status="accepted",
            supersedes="[ADR-old, 'ADR-a', ADR-b, ADR-gone]",
        ),
    )
    write(
        "docs/work/proposals/PROP-next/decisions/draft.md",
        _doc("PADR-draft", "Supersedes in part `ADR-old`: draft.\n", supersedes="ADR-a", status="proposed"),
    )
    graph = project(DocumentIndex.load(workspace), View(history=True))
    assert graph == project(DocumentIndex.load(workspace), View(history=True))
    return graph


def _id(target: Node | Unresolved) -> str:
    return target.id if isinstance(target, Node) else target.written


def test_all_partner_counts_match_ordinary_refs(workspace: Path, history: Graph) -> None:
    refs = [e for e in history.edges if e.relation in {"REFERENCES", "DEPENDS_ON"}]
    assert [(e.source.id, e.written) for e in refs if e.relation == "DEPENDS_ON"] == [
        ("PROP-next", "SPEC-old"),
        ("MS-next", "MS-base"),
        ("SPEC-new", "PROP-next"),
    ]
    assert {e.field for e in refs} == {"body", "depends_on", "proposals"}
    assert [(e.source.id, e.written) for e in refs if e.field == "proposals"] == [("MS-next", "PROP-next")]
    assert all(
        e.field == "supersedes" and e.source.id.startswith(("ADR-", "PADR-")) for e in history.edges if e not in refs
    )
    for node in history.nodes:
        outgoing = Counter(_id(e.target) for e in refs if e.source == node)
        incoming = Counter(e.source.id for e in refs if e.target == node)
        for direction, actual in (("in", incoming), ("out", outgoing)):
            _, _, groups, _ = ReferenceDocumentsUseCase().execute(workspace, node.id, direction, 0, 0)
            assert actual == {group.id: len(group.references) for group in groups}, (node.id, direction)


def _pair(edge: Edge, partner: Node | Unresolved) -> tuple[object, ...]:
    path = partner.path if isinstance(partner, Node) else None
    status = partner.status if isinstance(partner, Node) else None
    return _id(partner), path, status, edge.scope, edge.statement_line, edge.statement


def test_supersession_evidence_matches_both_directions(workspace: Path, history: Graph) -> None:
    edges = [e for e in history.edges if e.relation == "SUPERSEDES"]
    assert len(edges) == 5
    assert [e.source.id for e in edges if e.proposed] == ["PADR-draft"]
    assert [e.written for e in edges if e.scope == "whole"] == ["ADR-b"]
    for edge in edges:
        text = (workspace / edge.source.path).read_text(encoding="utf-8")
        assert text[edge.start : edge.end].strip("'") == edge.written
        assert text.splitlines()[edge.line - 1][edge.column - 1 :].startswith(text[edge.start : edge.end])
    keys = ("id", "path", "status", "scope", "line", "text")
    for node in history.nodes:
        if not node.id.startswith(("ADR-", "PADR-")):
            continue
        outgoing = [_pair(e, e.target) for e in edges if e.source == node]
        incoming = {_pair(e, e.source) for e in edges if e.target == node and not e.proposed}
        for direction, actual in (("in", incoming), ("out", outgoing)):
            _, total, rows, _ = SupersessionDocumentsUseCase().execute(workspace, node.id, direction, 0, 0)
            assert len(actual) == total
            assert Counter(actual) == Counter(tuple(row[k] for k in keys) for row in rows), (node.id, direction)
