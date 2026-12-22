from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import pytest
from devkit_core.base.errors import ArgumentError
from devkit_dist.base.errors import ConfigError

from devkit_docs.base.errors import DocsConfigError
from devkit_docs.features.documents.models.graph import Graph, Node, Unresolved, View
from devkit_docs.features.documents.repositories import graph
from devkit_docs.features.documents.repositories.graph_projection import Projection
from devkit_docs.features.documents.services.namespaces import namespace_resolver, require

_API = '[[tool.docs.namespaces]]\nname = "api"\npath = "api"\n'


def _projection(root: Path, files: dict[str, str], config: str | None) -> Projection:
    return Projection(root, files, config, namespace_resolver, require)


def _doc(identifier: str, body: str = "", **fields: str) -> str:
    header = "".join(f"{key}: {value}\n" for key, value in fields.items())
    return f"---\nid: {identifier}\n{header}---\n{body}"


def _rebuild(previous: Projection, current: Projection, expected: list[str]) -> Graph:
    baseline = previous.full()
    with patch.object(graph, "_edges", wraps=graph._edges) as extraction:
        actual = current.incremental(previous, baseline)
    assert [call.args[2].path for call in extraction.call_args_list] == sorted(expected)
    assert actual == current.full()
    return actual


def test_notices_and_duplicate_declarations_follow_captured_walk_order(tmp_path: Path) -> None:
    files = {
        "docs/y.md": _doc("UC-duplicate"),
        "docs/z.md": _doc("UC-broken", status="[]"),
        "docs/a/bad.md": _doc("UC-invalid", status="[]"),
        "docs/a/duplicate.md": _doc("UC-duplicate"),
    }
    index = _projection(tmp_path, files, None).index
    assert [problem.target_files for problem in index.problems] == [("docs/z.md",), ("docs/a/bad.md",)]
    assert [doc.path for doc in index.declares("UC-duplicate")] == ["docs/y.md", "docs/a/duplicate.md"]


def test_rule_only_edit_revisits_id_and_alias_sources(tmp_path: Path) -> None:
    files = {
        "docs/target.md": _doc("CAP-X-target", "1. **Valid**\n", aliases="[CAP-X-old]"),
        "docs/direct.md": _doc("UC-direct", "`CAP-X-target#valid`"),
        "docs/alias.md": _doc("UC-alias", "`CAP-X-old#valid` `CAP-X-old#valid`"),
        "docs/other.md": _doc("UC-other", "`UC-direct`"),
    }
    before = _projection(tmp_path, files, None)
    _rebuild(before, _projection(tmp_path, files, None), [])
    files["docs/target.md"] = _doc("CAP-X-target", aliases="[CAP-X-old]")
    result = _rebuild(before, _projection(tmp_path, files, None), ["docs/alias.md", "docs/direct.md", "docs/target.md"])
    assert [edge.rule_error for edge in result.edges] == ["missing", "missing", "missing", None]


def test_untouched_source_with_only_a_missing_alias(tmp_path: Path) -> None:
    files = {"docs/source.md": _doc("UC-source", "`UC-old`")}
    before = _projection(tmp_path, files, None)
    files["docs/new.md"] = _doc("UC-new", aliases="[UC-old]")
    after = _projection(tmp_path, files, None)
    resolved = _rebuild(before, after, list(files))
    assert resolved.edges[0].target == Node("UC-new", "docs/new.md", "", False, "global")
    missing = _rebuild(after, before, ["docs/source.md"])
    assert missing.edges[0].target == Unresolved("UC-old", "missing")


def test_move_alias_transfer_and_collisions(tmp_path: Path) -> None:
    source = _doc("UC-source", "`UC-a` `UC-old` `UC-new` `UC-b`")
    files = {"docs/source.md": source, "docs/a.md": _doc("UC-a", aliases="[UC-old]")}
    before = _projection(tmp_path, files, None)
    del files["docs/a.md"]
    files["docs/moved.md"] = _doc("UC-a", aliases="[UC-new]")
    files["docs/b.md"] = _doc("UC-b", aliases="[UC-old]")
    after = _projection(tmp_path, files, None)
    moved = _rebuild(before, after, list(files))
    assert [e.target.path for e in moved.edges if isinstance(e.target, Node)] == [
        "docs/moved.md",
        "docs/b.md",
        "docs/moved.md",
        "docs/b.md",
    ]
    files["docs/extra.md"] = _doc("UC-b", aliases="[UC-old]")
    collision = _projection(tmp_path, files, None)
    result = _rebuild(after, collision, ["docs/extra.md", "docs/source.md"])
    assert [e.target for e in result.edges if isinstance(e.target, Unresolved)] == [
        Unresolved("UC-old", "ambiguous"),
        Unresolved("UC-b", "ambiguous"),
    ]
    assert _rebuild(collision, after, ["docs/source.md"]) == moved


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
    before = _projection(tmp_path, files, None)
    assert next(e for e in before.full().edges if e.relation == "SUPERSEDES").scope == "whole"
    files["docs/extra.md"] = _doc("ADR-alias")
    after = _projection(tmp_path, files, None)
    result = _rebuild(before, after, ["docs/extra.md", "docs/new.md"])
    edge = next(e for e in result.edges if e.relation == "SUPERSEDES")
    assert (edge.scope, edge.statement) == ("partial", "the first paragraph.")
    files["docs/new.md"] = files["docs/new.md"].replace("first", "last")
    edited = _rebuild(after, _projection(tmp_path, files, None), ["docs/new.md"])
    assert next(e for e in edited.edges if e.relation == "SUPERSEDES").statement == "the last paragraph."


def test_settings_and_derived_scope_changes_rebuild_before_filtering(tmp_path: Path) -> None:
    bundle = "specs/2026-11/20261101-work"
    anchor = f"{bundle}/spec.md"
    files = {
        anchor: _doc("SPEC-work", namespace="api"),
        f"{bundle}/plan.md": _doc("PLAN-work", "`UC-source`"),
        "docs/source.md": _doc("UC-source", "`PLAN-work` `UC-missing`"),
        "docs/other.md": _doc("UC-other"),
    }
    plain = _projection(tmp_path, files, None)
    view = View(namespace="api")
    with pytest.raises(ArgumentError, match="--namespace api"):
        plain.select(plain.full(), view)

    registered = _projection(tmp_path, files, _API)
    full = _rebuild(plain, registered, list(files))
    assert len(registered.select(full, view).edges) == 3
    assert [e.written for e in registered.select(full, View(namespace="global")).edges] == ["UC-missing"]

    files[anchor] = _doc("SPEC-work")
    global_scope = _projection(tmp_path, files, _API)
    restored = _rebuild(registered, global_scope, list(files))
    assert len(global_scope.select(restored, View(namespace="global")).edges) == 3

    files[anchor] = _doc("SPEC-work", status="completed")
    historical = _projection(tmp_path, files, _API)
    complete = _rebuild(global_scope, historical, list(files))
    assert historical.select(complete, View(history=True)) == complete
    assert [e.target for e in historical.select(complete, View()).edges] == [Unresolved("UC-missing", "missing")]


def test_malformed_captured_settings_fail_instead_of_using_local_defaults(tmp_path: Path) -> None:
    with pytest.raises(ConfigError, match="invalid config"):
        _projection(tmp_path, {}, "[")
    with pytest.raises(DocsConfigError, match="namespaces"):
        _projection(tmp_path, {}, "tool.docs.namespaces = 1")
