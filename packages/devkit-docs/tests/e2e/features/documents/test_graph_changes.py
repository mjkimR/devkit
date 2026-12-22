"""Run the mounted comparison against real Git worktrees and a partial commit's temporary index."""

from __future__ import annotations

import json
import os
import shlex
import sys
from dataclasses import replace
from pathlib import Path
from typing import Any
from unittest.mock import patch

import pytest
from click.testing import CliRunner
from coresupport.git import git
from coresupport.git import repo as repo
from devkit_dist.cli import cli
from docs_support.contract import write_file

from devkit_docs.features.documents.models.graph import Graph
from devkit_docs.features.documents.repositories import graph_cache
from devkit_docs.features.documents.repositories.graph_projection import Projection
from devkit_docs.features.documents.usecases import graph_changes

_CACHE = ".devkit/transient/docs/document-graph.json"
_CONFIG = ".devkit/config.toml"
_MODEL = "docs/model.md"
_SOURCE = "docs/decision.md"
_API = '[[tool.docs.namespaces]]\nname = "api"\npath = "api"\n'


def _commit(root: Path) -> None:
    git(root, "add", ".")
    git(root, "commit", "-qm", "baseline")


@pytest.fixture
def project(repo: Path) -> Path:
    write_file(repo, ".devkit/.gitignore", "/transient/\n")
    (repo / ".devkit/transient").mkdir()
    write_file(repo, _MODEL, "---\nid: CAP-DOCS-document-model\n---\n")
    write_file(repo, _SOURCE, "---\nid: ADR-bare-planned-markers\n---\n" + "See `CAP-DOCS-document-model`.\n" * 3)
    _commit(repo)
    return repo


def _run(root: Path, *args: str, code: int = 0, text: bool = False) -> bytes:
    options = [] if text else ["--format", "json"]
    result = CliRunner().invoke(cli, ["docs", "graph", "changes", "-w", str(root), *args, *options])
    assert result.exit_code == code, (result.output, result.exception)
    assert not result.stderr
    return result.stdout_bytes


def _data(root: Path, *args: str, code: int = 0) -> dict[str, Any]:
    return json.loads(_run(root, *args, code=code))


def test_deleted_only_in_index_and_detail_pages(project: Path) -> None:
    git(project, "rm", "--cached", _MODEL)
    index = project / ".git/index"
    memo = write_file(project, ".devkit/transient/docs/document-index.json", "stale")
    files = [index, memo, project / _MODEL, project / _SOURCE]
    original = [path.read_bytes() for path in files]
    flags = ("--staged", "--history", "--namespace", "global")
    with patch.object(graph_cache, "load", side_effect=AssertionError), patch.object(graph_cache, "save") as save:
        (group,) = _data(project, *flags, "--check")["groups"]
        save.assert_not_called()
    assert original == [path.read_bytes() for path in files]
    assert _data(project, "--check")["groups"] == []
    assert (group["source"], group["kind"], group["count"]) == ("ADR-bare-planned-markers", "lost", 3)
    assert group["before"]["target_path"] == _MODEL and group["after"]["reason"] == "missing"
    assert b"after_reason=missing" in _run(project, *flags, text=True)
    detail = (*flags, "--detail", group["handle"], "--limit", "2")
    first = _data(project, *detail)
    last = _data(project, *detail, "--offset", str(first["next"]))
    assert last["next"] is None
    for line, item in enumerate(first["occurrences"] + last["occurrences"], 4):
        assert item["before"]["line"] == item["after"]["line"] == line
        assert item["before"]["field"] == item["after"]["field"] == "body"
    output = _run(project, *detail, text=True).decode()
    assert "[PAGE: total=3 offset=0 limit=2 count=2 next=2]" in output and "before_line=4" in output
    command = shlex.split(output.split("[NEXT_CMD: ")[1].rstrip("]\n"))
    assert set(detail) | {"-w", str(project), "--offset"} <= set(command) and command[-1] == "2"
    assert not (project / _CACHE).exists()
    git(project, "add", _MODEL)
    assert _data(project, *detail, code=2)["error"]["code"] == "ARGUMENT_INVALID"


def test_partial_commit_checks_only_its_temporary_index(project: Path) -> None:
    write_file(project, "docs/other.md", "---\nid: UC-other\n---\n`ADR-added`\n")
    git(project, "add", "docs/other.md")
    (project / _MODEL).unlink()
    git(project, "config", "core.hooksPath", ".git/hooks")
    hook = write_file(
        project,
        ".git/hooks/pre-commit",
        "#!/bin/sh\nset -eu\n"
        'export DEVKIT_GIT_INDEX_FILE="$(cd "$(dirname "$GIT_INDEX_FILE")" && pwd)/$(basename "$GIT_INDEX_FILE")"\n'
        "unset GIT_INDEX_FILE\n"
        f"{shlex.quote(sys.executable)} -m devkit_dist docs graph changes --staged --check --format json > result\n",
    )
    hook.chmod(0o755)
    git(project, "commit", "-qm", "partial", "--only", "--", _MODEL)
    (group,) = json.loads((project / "result").read_bytes())["groups"]
    assert (group["kind"], group["count"]) == ("lost", 3)


def test_cache_bytes_branch_and_hidden_membership(project: Path) -> None:
    write_file(project, "docs/.hidden.md", "---\nid: UC-hidden\n---\n`ADR-target`\n")
    write_file(project, "docs/ref.md", "---\nid: UC-ref\n---\n`UC-hidden`\n")
    _commit(project)
    for args in ([], ["--staged"]):
        assert _data(project, "--check", *args)["groups"] == []
    git(project, "switch", "-qc", "other")
    write_file(project, "docs/new.md", "---\nid: UC-new\n---\n`UC-one` `UC-two`\n")
    cache = project / _CACHE
    flags = ("--limit", "1")
    cold = _run(project, *flags)
    assert json.loads(cold)["next"] == 1 and not cache.exists()
    assert _run(project, *flags, "--refresh") == cold and b"UC-new" not in cache.read_bytes()
    assert _run(project, *flags) == cold
    cache.unlink()
    assert _run(project, *flags) == cold == _run(project, *flags, "--refresh")
    _commit(project)
    assert _data(project)["groups"] == []
    git(project, "switch", "-q", "main")
    assert _data(project)["groups"] == []


def test_prerequisite_transition_precedes_ordinary_edits(project: Path) -> None:
    anchor = "docs/proposals/PROP-a/"
    write_file(project, anchor + "proposal.md", "---\nid: PROP-a\ndepends_on: [PROP-target]\n---\n")
    target = write_file(project, anchor + "target-docs.md", "---\nid: PROP-target\n---\n")
    _commit(project)
    target.unlink()
    write_file(project, "docs/new.md", "---\nid: ADR-a\n---\n`UC-gone`\n")
    lost, added = _data(project, "--check")["groups"]
    assert (lost["kind"], added["kind"]) == ("lost", "added")
    assert lost["before"]["relation"] == "REFERENCES" and lost["before"]["target_path"] == anchor + "target-docs.md"
    assert lost["after"]["relation"] == "DEPENDS_ON" and lost["after"]["reason"] == "missing"


def test_replacement_and_settings_follow_the_selected_input(project: Path) -> None:
    config = write_file(project, _CONFIG, _API)
    write_file(project, "docs/old.md", "---\nid: ADR-old\n---\n")
    body = "---\nid: ADR-new\nsupersedes: ADR-old\n---\nSupersedes in part `ADR-old`: original.\n"
    new = write_file(project, "docs/new.md", body)
    _commit(project)
    config.write_text(_API.replace("api", "web"))
    new.write_text(body.replace("original", "staged"))
    git(project, "add", "-u")
    config.write_text(_API)
    new.write_text(body.replace("original", "working"))
    for label, flags in (("staged", ["--staged"]), ("working", [])):
        (change,) = _data(project, "--check", *flags)["groups"]
        assert change["before"]["statement"] == "original." and change["after"]["statement"] == f"{label}."
    for name in ("api", "web"):
        failure = _data(project, "--staged", "--namespace", name, code=2)
        assert failure["error"]["code"] == "ARGUMENT_INVALID"
    config.write_text("tool.docs.namespaces = 1")
    error = _data(project, "--refresh", code=2)["error"]
    assert error["code"] == "DOCS_CONFIG_INVALID" and "working tree" in error["message"]
    assert not (project / _CACHE).exists()


@pytest.mark.parametrize(
    "args",
    [
        ("--refresh", "--check"),
        ("--detail", "x", "--refresh"),
        ("--detail", "x", "--check"),
        ("--offset", "-1"),
        ("--limit", "0"),
        ("--limit", "501"),
    ],
)
def test_argument_errors(project: Path, args: tuple[str, ...]) -> None:
    assert _data(project, *args, code=2)["error"]["code"] == "ARGUMENT_INVALID"
    assert not (project / _CACHE).exists()


def test_failed_walk_or_concurrent_edit_never_publishes(project: Path) -> None:
    with patch.object(os, "scandir", side_effect=PermissionError("denied")):
        failure = _data(project, "--refresh", code=2)
        assert failure["error"]["code"] == "DOCS_GRAPH_SNAPSHOT" and "groups" not in failure

    def edit(*args: Any) -> dict[str, Any]:
        (project / _MODEL).unlink()
        return page(*args)

    page = graph_changes.page
    with patch.object(graph_changes, "page", edit):
        failure = _data(project, "--refresh", code=2)
        assert failure["error"]["code"] == "DOCS_GRAPH_CHANGED" and "groups" not in failure
        assert "working tree" in failure["error"]["message"] and "retry" in failure["error"]["advisory"]["fix"]
    assert not (project / _CACHE).exists()


def test_check_catches_missing_evidence_beyond_first_page_and_keeps_notices(project: Path) -> None:
    write_file(project, "docs/new.md", "---\nid: UC-new\n---\n`UC-one` `UC-two`\n")
    write_file(project, "docs/bad.md", "---\nid: [x]\n---\n")
    result = _data(project, "--limit", "1", "--check", "--strict", code=1)
    assert result["next"] == 1 and result["notices"][0]["code"] == "DOCS_DOCUMENT_INVALID"

    def omit_last(self: Projection, previous: Projection, baseline: Graph) -> Graph:
        full = self.full()
        return replace(full, edges=full.edges[:-1])

    with patch.object(Projection, "incremental", omit_last):
        failure = _data(project, "--limit", "1", "--check", code=2)
    assert failure["error"]["code"] == "DOCS_GRAPH_MISMATCH" and "working tree" in failure["error"]["message"]
    assert failure["error"]["advisory"]["fix"] and failure["notices"] == result["notices"]
    assert "groups" not in failure and not (project / _CACHE).exists()


def test_check_verifies_groups_even_when_view_hides_them(project: Path) -> None:
    write_file(project, "docs/decisions/old.md", "---\nid: ADR-old\nstatus: superseded\n---\n`UC-gone`\n")
    assert not _data(project)["groups"]
    groups = graph_changes.groups
    dropped = False

    def omit_once(before: Graph, after: Graph, unchanged: set[str]) -> tuple[Any, ...]:
        nonlocal dropped
        changes = groups(before, after, unchanged)
        if changes and not dropped:
            dropped = True
            return ()
        return changes

    with patch.object(graph_changes, "groups", omit_once):
        error = _data(project, "--check", code=2)["error"]
    assert error["code"] == "DOCS_GRAPH_MISMATCH" and "groups" in error["message"]


def test_check_verifies_notices_even_when_graphs_agree(project: Path) -> None:
    write_file(project, "docs/bad.md", "---\nid: [x]\n---\n")
    full = Projection.full

    def drop_warning(self: Projection) -> Graph:
        self.index.problems.clear()
        return full(self)

    with patch.object(Projection, "full", drop_warning):
        failure = _data(project, "--check", code=2)
    assert failure["error"]["code"] == "DOCS_GRAPH_MISMATCH"
    assert failure["notices"][0]["code"] == "DOCS_DOCUMENT_INVALID"
