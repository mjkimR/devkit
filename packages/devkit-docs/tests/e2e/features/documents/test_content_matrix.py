"""Follow the two incoming routes in MAT-document-content-graph through the mounted CLI."""

from __future__ import annotations

import json
import sqlite3
import sys
from importlib.util import find_spec
from pathlib import Path
from typing import Any

import pytest
from click.testing import CliRunner
from coresupport.git import git
from coresupport.git import repo as repo
from devkit_dist.cli import cli
from docs_support.contract import write_file

_SEED = "UX-read-supporting-artifact"
_FIRST = "UX-browse-formal-documents"
_SECOND = "UX-formal-document-relations"
_UC = "UC-read-formal-document"
_CAP = "CAP-VIEW-repository-viewer"
_TRIGGER = "Open supporting file"
_BULLET = "- Independent detail/support links and Back to previous document."
_FEEDBACK = {_FIRST: "Path/source context", _SECOND: "Parent-relative path and selected source retained"}
_RULE = "1. **Supporting reads**: Keep the source.\n"
_MATRICES = ("element-action", "step-element")
_ENGINE = pytest.mark.skipif(
    sqlite3.sqlite_version_info < (3, 45) or find_spec("graphqlite") is None,
    reason="Requires GraphQLite and SQLite 3.45+",
)


def _row(feedback: str, *, trigger: str = _TRIGGER, capability: str = _CAP) -> str:
    return f"| {trigger} | `{_UC}` 5 | populated | loading | `{_SEED}` | `{capability}` | {feedback} |\n"


def _screen(root: Path, identifier: str, rows: str, content: str = "") -> None:
    write_file(
        root,
        f"docs/{identifier}.md",
        f"---\nid: {identifier}\n---\n## 2. Content\n\n{content}\n\n## 4. Interactions\n\n"
        "| Trigger | Step | From | To | Target | Capability | Feedback |\n"
        "| --- | --- | --- | --- | --- | --- | --- |\n"
        f"{rows}",
    )


@pytest.fixture
def project(repo: Path) -> Path:
    write_file(repo, ".devkit/.gitignore", "/transient/\n")
    (repo / ".devkit/transient").mkdir()
    write_file(repo, "docs/target.md", f"---\nid: {_SEED}\n---\n")
    write_file(repo, "docs/viewer.md", f"---\nid: {_CAP}\n---\n{_RULE}2. **Bytes and formats**: Show raw bytes.\n")
    step = f"---\nid: {_UC}\n---\n## 2. Main Success Scenario\n\n5. Open a supporting file.\n"
    write_file(repo, "docs/read.md", step)
    _screen(repo, _FIRST, _row(_FEEDBACK[_FIRST]), _BULLET)
    _screen(repo, _SECOND, _row(_FEEDBACK[_SECOND]))
    git(repo, "add", ".")
    git(repo, "commit", "-qm", "two incoming routes")
    return repo


def _data(root: Path, *args: str, code: int = 0) -> dict[str, Any]:
    result = CliRunner().invoke(cli, ["docs", "graph", *args, "-w", str(root), "--format", "json"])
    assert result.exit_code == code, (result.output, result.exception)
    assert not result.stderr
    return json.loads(result.stdout)


def _routes(root: Path, name: str) -> list[dict[str, Any]]:
    data = _data(root, "paths", _SEED, "--direction", "in", "--matrix", name)
    assert (data["matrix"], data["seed"], data["direction"]) == (name, _SEED, "in")
    assert data["total"] == len(data["routes"]) and not data["truncated"]
    return data["routes"]


def _expand(root: Path, name: str) -> list[dict[str, Any]]:
    rows = []
    for route in _routes(root, name):
        page = _data(root, "detail", route["handle"])
        assert route["count"] == len(page["occurrences"])
        rows.extend(page["occurrences"])
    return rows


def test_both_matrices_recover_the_same_two_rows_without_engine(project: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(sys.modules, "graphqlite", None)
    monkeypatch.setitem(sys.modules, "devkit_docs.features.documents.repositories.cypher", None)
    evidence = _expand(project, "element-action")
    assert evidence == _expand(project, "step-element")
    assert [row["source"] for row in evidence] == [_FIRST, _SECOND]
    assert len({row["occurrence"] for row in evidence}) == 2
    for name in _MATRICES:
        routes = _routes(project, name)
        assert [route["source"] for route in routes] == [_FIRST, _SECOND]
        for route in routes:
            assert (route["count"], route["trigger"], route["item"]) == (1, _TRIGGER, "absent")
            assert (route["from"], route["to"]) == ("populated", "loading")
            assert _SEED in route["target"]
            if name == "step-element":
                assert route["coordinate"] == f"{_UC} 5"
    for row in evidence:
        text = (project / row["path"]).read_text(encoding="utf-8")
        assert text[row["start"] : row["end"]].strip() == _row(_FEEDBACK[row["source"]]).strip()
        assert row["item"]["reason"] == "absent"
        (step,) = row["steps"]
        assert (step["id"], step["key"]) == (_UC, "5")
        assert row["target"]["id"] == _SEED
        assert row["capabilities"][0]["id"] == _CAP


@pytest.mark.parametrize("name", _MATRICES)
def test_repeated_route_pages_feedback_and_rejects_stale_handles(project: Path, name: str) -> None:
    original = _row(_FEEDBACK[_FIRST])
    _screen(project, _FIRST, original + _row("Another source"), _BULLET)
    first, second = _routes(project, name)
    assert (first["count"], second["count"]) == (2, 1)
    args = ("detail", first["handle"], "--limit", "1")
    a = _data(project, *args)
    assert a["next"] == 1 and a["truncated"]
    b = _data(project, *args, "--offset", "1")
    assert b["next"] is None and not b["truncated"]
    feedback = [row["cells"][-1] for row in a["occurrences"] + b["occurrences"]]
    assert feedback == [_FEEDBACK[_FIRST], "Another source"]
    _screen(project, _FIRST, original, _BULLET)
    assert _data(project, *args, code=2)["error"]["code"] == "ARGUMENT_INVALID"
    assert [row["source"] for row in _expand(project, name)] == [_FIRST, _SECOND]


def _query(root: Path, statement: str) -> list[dict[str, Any]]:
    data = _data(root, "query", statement, "--params", json.dumps({"id": _SEED}))
    assert not data["truncated"]
    return data["rows"]


def _compare_query(root: Path, *, keyed: bool = False) -> list[dict[str, Any]]:
    rows = _expand(root, "element-action")
    assert rows == _expand(root, "step-element")
    item_match = "OPTIONAL MATCH (i)-[:ON_ITEM]->(c:ContentItem) " if keyed else ""
    item_column = ", c.key AS item" if keyed else ""
    statement = (
        "MATCH (i:Interaction)-[:TARGETS]->(:Document {id: $id}) "
        "OPTIONAL MATCH (i)-[:SERVES]->(s:Step) "
        f"{item_match}RETURN i.source AS element, i.occurrence AS row_id, i.trigger AS action, "
        f"s.key AS step_key, i.feedback AS feedback{item_column} ORDER BY element, row_id"
    )
    assert _query(root, statement) == [
        {
            "element": row["source"],
            "row_id": row["occurrence"],
            "action": row["trigger"],
            "step_key": row["steps"][0]["key"],
            "feedback": row["cells"][-1],
            **({"item": row["item"]["key"] if row["item"]["id"] else None} if keyed else {}),
        }
        for row in rows
    ]
    return rows


@_ENGINE
def test_query_and_matrices_lose_only_the_deleted_row_after_refresh(project: Path) -> None:
    first, second = _compare_query(project)
    assert first["source"] == _FIRST and second["source"] == _SECOND
    _screen(project, _FIRST, "", _BULLET)
    _data(project, "changes", "--refresh")
    assert _compare_query(project) == [second]


@_ENGINE
def test_key_survives_renaming_but_not_a_duplicate_declaration(project: Path) -> None:
    trigger = _TRIGGER + " {item:files}"
    row = _row(_FEEDBACK[_FIRST], trigger=trigger)
    bullet = _BULLET + " {#item:files}"
    renamed = "- File links {#item:files}"
    for content in (bullet, renamed):
        _screen(project, _FIRST, row, content)
        first, second = _compare_query(project, keyed=True)
        assert first["trigger"] == _TRIGGER and first["cells"][0] == trigger
        assert (first["item"]["id"], first["item"]["key"]) == (_FIRST, "files")
        assert second["item"]["reason"] == "absent"
    _screen(project, _FIRST, row, bullet + "\n" + renamed)
    first, _ = _compare_query(project, keyed=True)
    assert first["item"]["reason"] == "ambiguous"


@_ENGINE
def test_capability_fragments_split_routes_and_keep_missing_rule_evidence(project: Path) -> None:
    fragments = ("supporting-reads", "bytes-and-formats")
    rows = "".join(_row(_FEEDBACK[_FIRST], capability=f"{_CAP}#{fragment}") for fragment in fragments)
    _screen(project, _FIRST, rows, _BULLET)
    statement = (
        "MATCH (i:Interaction)-[:TARGETS]->(:Document {id: $id}) "
        "OPTIONAL MATCH (i)-[r:USES_CAPABILITY]->(d:Document) "
        "RETURN i.occurrence AS row_id, d.id AS cap, r.written AS written, "
        "r.fragment AS fragment, r.rule_error AS rule_error ORDER BY row_id"
    )
    for missing in (False, True):
        if missing:
            path = project / "docs/viewer.md"
            path.write_text(path.read_text(encoding="utf-8").replace(_RULE, ""), encoding="utf-8")
        evidence = _expand(project, "element-action")
        assert evidence == _expand(project, "step-element")
        expected = []
        for row in evidence:
            (cap,) = row["capabilities"]
            assert cap["id"] == _CAP
            edge = {k: cap[k] for k in ("written", "fragment", "rule_error")}
            expected.append({"row_id": row["occurrence"], "cap": cap["id"], **edge})
        assert _query(project, statement) == sorted(expected, key=lambda item: item["row_id"])
        for name in _MATRICES:
            assert [route["count"] for route in _routes(project, name)] == [1, 1, 1]
        assert {
            (row["capabilities"][0]["fragment"], row["capabilities"][0]["rule_error"])
            for row in evidence
            if row["source"] == _FIRST
        } == {("supporting-reads", "missing" if missing else None), ("bytes-and-formats", None)}


@_ENGINE
def test_no_step_link_from_malformed_key_prefix(project: Path) -> None:
    original = _row("Prefix")
    _screen(project, _FIRST, original.replace("` 5 |", "` 5.2 |"))
    query = (
        "MATCH (i:Interaction)-[:TARGETS]->(:Document {id: $id}) "
        "OPTIONAL MATCH (i)-[:SERVES]->(s:Step) RETURN i.source AS element, s.key AS key"
    )
    assert {r["element"]: r["key"] for r in _query(project, query)} == {_FIRST: None, _SECOND: "5"}
    for name in _MATRICES:
        row = next(r for r in _routes(project, name) if r["source"] == _FIRST)
        assert "malformed" in row["steps"]
        if name == "step-element":
            assert row["coordinate"] == "unresolved"
    _screen(project, _FIRST, original.replace("` 5 |", f"` 5.2, `{_UC}` 5 |"))
    assert sorted(r["coordinate"] for r in _routes(project, "step-element") if r["source"] == _FIRST) == [
        f"{_UC} 5",
        "unresolved",
    ]


@pytest.mark.parametrize("key", ["absent", "invalid"])
def test_item_key_distinct_from_status(project: Path, key: str) -> None:
    plain = _row("Plain", trigger=_TRIGGER if key == "absent" else _TRIGGER + " {item:BAD}")
    keyed = _row("Keyed", trigger=_TRIGGER + f" {{item:{key}}}")
    _screen(project, _FIRST, plain + keyed, _BULLET + f" {{#item:{key}}}")
    for name in _MATRICES:
        items = [r["item"] for r in _data(project, "paths", _FIRST, "--matrix", name)["routes"]]
        assert set(items) == {key, f"{{item:{key}}}"}
        result = CliRunner().invoke(cli, ["docs", "graph", "paths", _FIRST, "--matrix", name, "-w", str(project)])
        assert result.exit_code == 0
        assert all(f"item={item}" in result.stdout for item in items)


def test_alias_paths_distinguish_physical_coordinates_and_targets_before_paging(project: Path) -> None:
    for side in ("left", "right"):
        write_file(
            project,
            f"docs/{side}.md",
            f"---\nid: UC-copy\naliases: [UC-{side}]\n---\n## Main Success Scenario\n5. Read\n",
        )
        write_file(project, f"docs/ux-{side}.md", f"---\nid: UX-copy\naliases: [UX-{side}]\n---\n")
    row = _row("Both").replace(f"`{_UC}` 5", "`UC-left` 5, `UC-right` 5")
    _screen(project, _FIRST, row.replace(_SEED, "UX-left") + row.replace(_SEED, "UX-right"))

    def page(name: str, offset: int) -> dict[str, Any]:
        return _data(project, "paths", _FIRST, "--matrix", name, "--offset", str(offset), "--limit", "1")["routes"][0]

    for i, side in enumerate(("left", "right")):
        entry = page("step-element", 2 * i)
        assert f"docs/{side}.md" in entry["coordinate"]
        assert "docs/left.md" in entry["steps"] and "docs/right.md" in entry["steps"]
        assert f"docs/ux-{side}.md" in page("element-action", i)["target"]
