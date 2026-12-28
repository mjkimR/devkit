"""Resolve entry fragments in the live graph and reopen a loss from captured snapshots."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from click.testing import CliRunner
from coresupport.git import git
from coresupport.git import repo as repo
from devkit_dist.cli import cli
from docs_support.contract import write_file, write_project
from docs_support.graph_engine import needs_engine

from devkit_docs.features.documents import DocumentIndex
from devkit_docs.features.documents.models.graph import Unresolved, View
from devkit_docs.features.documents.usecases.graph import project

_GLOSSARY = "docs/reference/knowledge/animation/glossary.md"
_HEADER = "---\nid: KN-sprites\ntype: glossary\naliases: [KN-old]\n---\n"
_PIVOT = "## Pivot {#pivot}\n"
_ORIGIN = "## Origin {#origin}\n"
_SOURCE = "docs/guide.md"


def _graph(root: Path, *args: str, text: bool = False, code: int = 0) -> str:
    options = [] if text else ["--format", "json"]
    result = CliRunner().invoke(cli, ["docs", "graph", *args, "-w", str(root), *options])
    assert result.exit_code == code, (result.output, result.exception)
    assert not result.stderr
    return result.stdout


def _data(root: Path, *args: str, code: int = 0) -> dict[str, Any]:
    return json.loads(_graph(root, *args, code=code))


def test_entry_fragment_and_failure_follow_document_resolution(tmp_path: Path) -> None:
    write_file(tmp_path, _GLOSSARY, _HEADER + _PIVOT * 2 + _ORIGIN)
    text = (
        "---\nid: UC-guide\n---\n"
        "π `KN-old#origin` [KN-sprites#pivot] `KN-old#gone` `KN-old#` `KN-old#2-key` "
        "`KN-old` `KN-absent#BAD`"
    )
    write_file(tmp_path, _SOURCE, text)
    graph = project(DocumentIndex.load(tmp_path), View())
    *edges, missing = graph.edges
    assert [edge.fragment for edge in edges] == ["origin", "pivot", "gone", "", "2-key", None]
    assert [edge.endpoint[2] for edge in edges] == [None, "ambiguous", "missing", "invalid", "invalid", None]
    assert all(edge.endpoint[:2] == ("KN-sprites", _GLOSSARY) for edge in edges)
    assert missing.target == Unresolved("KN-absent", "missing") and missing.fragment == "BAD"
    for edge in graph.edges:
        assert edge.rule_error is edge.source_rule is None
        suffix = "" if edge.fragment is None else f"#{edge.fragment}"
        assert text[edge.start : edge.end] == edge.written + suffix


def test_staged_key_deletion_reopens_untouched_alias_citations(repo: Path) -> None:
    write_project(repo, capabilities=False)
    glossary = write_file(repo, _GLOSSARY, _HEADER + _PIVOT + _ORIGIN)
    write_file(
        repo,
        "docs/packages/tools/reference/knowledge/equipment/glossary.md",
        "---\nid: KN-tools\ntype: glossary\n---\n" + _PIVOT,
    )
    text = "---\nid: UC-guide\n---\nπ `KN-old#pivot` [KN-old#pivot]\n`KN-sprites#origin` `KN-tools#pivot`\n"
    source = write_file(repo, _SOURCE, text)
    git(repo, "add", "docs")
    git(repo, "commit", "-qm", "glossaries")
    glossary.write_text(_HEADER + _ORIGIN, encoding="utf-8")
    git(repo, "add", _GLOSSARY)
    glossary.write_text(_HEADER + _PIVOT.replace("Pivot", "New name") + _ORIGIN, encoding="utf-8")
    assert _data(repo, "changes")["groups"] == []
    (group,) = _data(repo, "changes", "--staged")["groups"]
    assert (group["kind"], group["fragment"], group["count"]) == ("lost", "pivot", 2)
    assert group["before"]["reason"] is None and group["after"]["reason"] == "missing"
    detail = _data(repo, "detail", group["handle"])
    assert detail["staged"] and detail["total"] == 2
    for item in detail["occurrences"]:
        assert item["source_path"] == _SOURCE and item["source_rule"] is None and item["fragment"] == "pivot"
        for side in ("before", "after"):
            citation = item[side]
            assert citation["written"] == "KN-old" and citation["target"] == "KN-sprites"
            assert citation["target_path"] == _GLOSSARY and citation["rule_error"] is None
            assert citation["reason"] == group[side]["reason"]
            assert citation["line"] == 4 and citation["column"] == citation["start"] - text.index("π") + 1
            assert text[citation["start"] : citation["end"]] == "KN-old#pivot"
    output = _graph(repo, "detail", group["handle"], text=True)
    assert "fragment=pivot" in output and "after_reason=missing" in output and "rule_error" not in output
    git(repo, "add", _GLOSSARY)
    assert _data(repo, "changes", "--staged")["groups"] == []
    assert _data(repo, "detail", group["handle"], code=2)["error"]["code"] == "ARGUMENT_INVALID"
    assert source.read_bytes() == text.encode()


def test_path_detail_tracks_key_failure_without_rule_fields(tmp_path: Path) -> None:
    root = write_project(tmp_path, capabilities=False)
    glossary = write_file(root, _GLOSSARY, _HEADER + _ORIGIN)
    write_file(root, _SOURCE, "---\nid: UC-guide\n---\n`KN-old#pivot`\n")
    (hop,) = _data(root, "paths", "UC-guide")["hops"]
    assert hop["target_path"] == _GLOSSARY and hop["reason"] == "missing"
    assert hop["fragments"] == [{"fragment": "pivot", "count": 1}]
    (item,) = _data(root, "detail", hop["handle"])["occurrences"]
    assert item["reason"] == "missing" and item["fragment"] == "pivot" and item["rule_error"] is None
    output = _graph(root, "paths", "UC-guide", text=True)
    assert "entries=pivot" in output and "rules=" not in output
    glossary.write_text(_HEADER + _PIVOT + _ORIGIN, encoding="utf-8")
    assert _data(root, "detail", hop["handle"], code=2)["error"]["code"] == "ARGUMENT_INVALID"


def test_document_loss_even_when_the_entry_was_already_missing(repo: Path) -> None:
    write_project(repo, capabilities=False)
    glossary = write_file(repo, _GLOSSARY, _HEADER + _ORIGIN)
    write_file(repo, _SOURCE, "---\nid: UC-guide\n---\n`KN-sprites#pivot`\n")
    git(repo, "add", "docs")
    git(repo, "commit", "-qm", "missing key")
    glossary.unlink()
    (group,) = _data(repo, "changes")["groups"]
    assert group["kind"] == "lost" and group["fragment"] == "pivot"
    assert group["before"]["reason"] == group["after"]["reason"] == "missing"
    assert group["before"]["target_path"] == _GLOSSARY and group["after"]["target_path"] is None


@needs_engine
def test_query_keeps_canonical_document_for_missing_entry(tmp_path: Path) -> None:
    root = write_project(tmp_path, capabilities=False)
    write_file(root, _GLOSSARY, _HEADER + _ORIGIN)
    write_file(root, _SOURCE, "---\nid: UC-guide\n---\n`KN-old#pivot`\n")
    query = (
        "MATCH (:Document)-[r:REFERENCES]->(d:Document) "
        "RETURN d.id AS parent, r.fragment AS entry, r.rule_error AS error"
    )
    assert _data(root, "query", query)["rows"] == [{"parent": "KN-sprites", "entry": "pivot", "error": None}]
