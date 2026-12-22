"""Project captured documents without reading the files on disk."""

from __future__ import annotations

from pathlib import Path

import pytest
from devkit_core.base.errors import ArgumentError
from devkit_dist.base.errors import ConfigError

from devkit_docs.base.errors import DocsConfigError
from devkit_docs.features.documents.models.graph import Graph, Node, Unresolved, View
from devkit_docs.features.documents.repositories.graph_inputs import Snapshot, load
from devkit_docs.features.documents.usecases.graph import project

_API = '[[tool.docs.namespaces]]\nname = "api"\npath = "api"\n'
_ALL = View(history=True)


def _graph(root: Path, files: dict[str, str], config: str | None = None, view: View = _ALL) -> Graph:
    index, namespaces = load(root, Snapshot("test", files, config))
    return project(index, view, files=files, namespaces=namespaces)


def _doc(identifier: str, body: str = "", **fields: str) -> str:
    header = "".join(f"{key}: {value}\n" for key, value in fields.items())
    return f"---\nid: {identifier}\n{header}---\n{body}"


def test_notices_and_duplicate_declarations_follow_captured_walk_order(tmp_path: Path) -> None:
    files = {
        "docs/y.md": _doc("UC-duplicate"),
        "docs/z.md": _doc("UC-broken", status="[]"),
        "docs/a/bad.md": _doc("UC-invalid", status="[]"),
        "docs/a/duplicate.md": _doc("UC-duplicate"),
    }
    index, _ = load(tmp_path, Snapshot("test", files, None))
    assert [problem.target_files for problem in index.problems] == [("docs/z.md",), ("docs/a/bad.md",)]
    assert [doc.path for doc in index.declares("UC-duplicate")] == ["docs/y.md", "docs/a/duplicate.md"]


def test_rule_edit_reaches_untouched_id_and_alias_sources(tmp_path: Path) -> None:
    files = {
        "docs/target.md": _doc("CAP-X-target", "1. **Valid**\n", aliases="[CAP-X-old]"),
        "docs/direct.md": _doc("UC-direct", "`CAP-X-target#valid`"),
        "docs/alias.md": _doc("UC-alias", "`CAP-X-old#valid` `CAP-X-old#valid`"),
        "docs/other.md": _doc("UC-other", "`UC-direct`"),
    }
    assert {edge.rule_error for edge in _graph(tmp_path, files).edges} == {None}
    files["docs/target.md"] = _doc("CAP-X-target", aliases="[CAP-X-old]")
    assert [edge.rule_error for edge in _graph(tmp_path, files).edges] == ["missing", "missing", "missing", None]


def test_new_alias_resolves_an_untouched_source(tmp_path: Path) -> None:
    files = {"docs/source.md": _doc("UC-source", "`UC-old`")}
    assert _graph(tmp_path, files).edges[0].target == Unresolved("UC-old", "missing")
    files["docs/new.md"] = _doc("UC-new", aliases="[UC-old]")
    assert _graph(tmp_path, files).edges[0].target == Node("UC-new", "docs/new.md", "", False, "global")


def test_move_alias_transfer_and_collisions(tmp_path: Path) -> None:
    files = {
        "docs/source.md": _doc("UC-source", "`UC-a` `UC-old` `UC-new` `UC-b`"),
        "docs/moved.md": _doc("UC-a", aliases="[UC-new]"),
        "docs/b.md": _doc("UC-b", aliases="[UC-old]"),
    }
    moved = _graph(tmp_path, files)
    assert [edge.target.path for edge in moved.edges if isinstance(edge.target, Node)] == [
        "docs/moved.md",
        "docs/b.md",
        "docs/moved.md",
        "docs/b.md",
    ]
    files["docs/extra.md"] = _doc("UC-b", aliases="[UC-old]")
    assert [edge.target for edge in _graph(tmp_path, files).edges if isinstance(edge.target, Unresolved)] == [
        Unresolved("UC-old", "ambiguous"),
        Unresolved("UC-b", "ambiguous"),
    ]


def test_supersession_depends_on_a_third_name_and_uses_only_captured_text(tmp_path: Path) -> None:
    files = {
        "docs/old.md": _doc("ADR-old", status="superseded", superseded_by="ADR-alias"),
        "docs/new.md": _doc(
            "ADR-new",
            "Supersedes in part `ADR-old`: the first paragraph.\n",
            supersedes="ADR-old",
            aliases="[ADR-alias]",
        ),
    }
    write = tmp_path / "docs/new.md"
    write.parent.mkdir()
    write.write_text(files["docs/new.md"].replace("first", "disk"), encoding="utf-8")
    assert next(e for e in _graph(tmp_path, files).edges if e.relation == "SUPERSEDES").scope == "whole"
    files["docs/extra.md"] = _doc("ADR-alias")
    edge = next(e for e in _graph(tmp_path, files).edges if e.relation == "SUPERSEDES")
    assert (edge.scope, edge.statement) == ("partial", "the first paragraph.")


def test_settings_and_derived_scope_apply_before_filtering(tmp_path: Path) -> None:
    bundle = "specs/2026-11/20261101-work"
    anchor = f"{bundle}/spec.md"
    files = {
        anchor: _doc("SPEC-work", namespace="api"),
        f"{bundle}/plan.md": _doc("PLAN-work", "`UC-source`"),
        "docs/source.md": _doc("UC-source", "`PLAN-work` `UC-missing`"),
        "docs/other.md": _doc("UC-other"),
    }
    api, shared = View(namespace="api"), View(namespace="global")
    with pytest.raises(ArgumentError, match="--namespace api"):
        _graph(tmp_path, files, view=api)
    assert len(_graph(tmp_path, files, _API, api).edges) == 3
    assert [edge.written for edge in _graph(tmp_path, files, _API, shared).edges] == ["UC-missing"]

    files[anchor] = _doc("SPEC-work")
    assert len(_graph(tmp_path, files, _API, shared).edges) == 3

    files[anchor] = _doc("SPEC-work", status="completed")
    assert len(_graph(tmp_path, files, _API).edges) == 3
    assert [edge.target for edge in _graph(tmp_path, files, _API, View()).edges] == [
        Unresolved("UC-missing", "missing")
    ]


def test_malformed_captured_settings_fail_instead_of_using_local_defaults(tmp_path: Path) -> None:
    with pytest.raises(ConfigError, match="invalid config"):
        load(tmp_path, Snapshot("test", {}, "["))
    with pytest.raises(DocsConfigError, match="namespaces"):
        load(tmp_path, Snapshot("test", {}, "tool.docs.namespaces = 1"))
