"""Run the mounted comparison against real Git worktrees."""

from __future__ import annotations

import json
import os
import shlex
from pathlib import Path
from typing import Any
from unittest.mock import patch

import pytest
from click.testing import CliRunner
from coresupport.git import git
from coresupport.git import repo as repo
from devkit_core.base.errors import ArgumentError
from devkit_dist.cli import cli
from docs_support.contract import write_file

from devkit_docs.features.documents.usecases import graph_changes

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


def _run(root: Path, *args: str, code: int = 0, text: bool = False, command: str = "changes") -> bytes:
    options = [] if text else ["--format", "json"]
    result = CliRunner().invoke(cli, ["docs", "graph", command, "-w", str(root), *args, *options])
    assert result.exit_code == code, (result.output, result.exception)
    assert not result.stderr
    return result.stdout_bytes


def _files(root: Path) -> dict[str, bytes]:
    return {str(path.relative_to(root)): path.read_bytes() for path in root.rglob("*") if path.is_file()}


def _data(root: Path, *args: str, code: int = 0) -> dict[str, Any]:
    return json.loads(_run(root, *args, code=code))


def _detail(root: Path, *args: str, code: int = 0) -> dict[str, Any]:
    return json.loads(_run(root, *args, code=code, command="detail"))


def test_deleted_only_in_index_and_detail_pages(project: Path) -> None:
    git(project, "rm", "--cached", _MODEL)
    write_file(project, ".devkit/transient/docs/document-index.json", "stale")
    original = _files(project)
    flags = ("--staged", "--history", "--namespace", "global")
    (group,) = _data(project, *flags)["groups"]
    assert _data(project)["groups"] == []
    assert _files(project) == original
    assert (group["source"], group["kind"], group["count"]) == ("ADR-bare-planned-markers", "lost", 3)
    assert group["before"]["target_path"] == _MODEL and group["after"]["reason"] == "missing"
    assert b"after_reason=missing" in _run(project, *flags, text=True)
    detail = (group["handle"], "--limit", "2")
    first = _detail(project, *detail)
    last = _detail(project, *detail, "--offset", str(first["next"]))
    assert last["next"] is None
    for line, item in enumerate(first["occurrences"] + last["occurrences"], 4):
        assert item["before"]["line"] == item["after"]["line"] == line
        assert item["before"]["field"] == item["after"]["field"] == "body"
    output = _run(project, *detail, text=True, command="detail").decode()
    assert "[PAGE: total=3 offset=0 limit=2 count=2 next=2]" in output and "before_line=4" in output
    command = shlex.split(output.split("[NEXT_CMD: ")[1].rstrip("]\n"))
    assert set(detail) | {"-w", str(project), "--offset"} <= set(command) and command[-1] == "2"
    assert "before_proposed" not in output and "before_occurrence" not in output
    write_file(project, "docs/unrelated.md", "---\nid: UC-unrelated\n---\n")
    git(project, "add", "docs/unrelated.md")
    assert _detail(project, *detail)["occurrences"] == first["occurrences"]
    git(project, "add", _MODEL)
    error = _detail(project, *detail, code=2)["error"]
    assert error["code"] == "ARGUMENT_INVALID"
    assert "graph changes --staged --history --namespace global" in error["advisory"]["fix"]


def test_prerequisite_transition_precedes_ordinary_edits(project: Path) -> None:
    anchor = "docs/work/proposals/PROP-a/"
    write_file(project, anchor + "proposal.md", "---\nid: PROP-a\ndepends_on: [PROP-target]\n---\n")
    target = write_file(project, anchor + "target-docs.md", "---\nid: PROP-target\n---\n")
    _commit(project)
    target.unlink()
    write_file(project, "docs/new.md", "---\nid: ADR-a\n---\n`UC-gone`\n")
    lost, added = _data(project)["groups"]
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
        (change,) = _data(project, *flags)["groups"]
        assert change["before"]["statement"] == "original." and change["after"]["statement"] == f"{label}."
    for name in ("api", "web"):
        failure = _data(project, "--staged", "--namespace", name, code=2)
        assert failure["error"]["code"] == "ARGUMENT_INVALID"
    config.write_text("tool.docs.namespaces = 1")
    error = _data(project, code=2)["error"]
    assert error["code"] == "DOCS_CONFIG_INVALID" and "working tree" in error["message"]


@pytest.mark.parametrize(
    "args",
    [
        ("--offset", "-1"),
        ("--limit", "0"),
        ("--limit", "501"),
    ],
)
def test_argument_errors(project: Path, args: tuple[str, ...]) -> None:
    assert _data(project, *args, code=2)["error"]["code"] == "ARGUMENT_INVALID"


def test_failed_walk_or_concurrent_edit_returns_no_report(project: Path) -> None:
    with patch.object(os, "scandir", side_effect=PermissionError("denied")):
        failure = _data(project, code=2)
        assert failure["error"]["code"] == "DOCS_GRAPH_SNAPSHOT" and "groups" not in failure

    def edit(*args: Any) -> dict[str, Any]:
        (project / _MODEL).unlink()
        return page(*args)

    page = graph_changes.page
    with patch.object(graph_changes, "page", edit):
        failure = _data(project, code=2)
        assert failure["error"]["code"] == "DOCS_GRAPH_CHANGED" and "groups" not in failure
        assert "working tree" in failure["error"]["message"] and "retry" in failure["error"]["advisory"]["fix"]


def test_branches_untracked_and_hidden_documents(project: Path) -> None:
    write_file(project, "docs/.hidden.md", "---\nid: UC-hidden\n---\n`ADR-target`\n")
    write_file(project, "docs/ref.md", "---\nid: UC-ref\n---\n`UC-hidden`\n")
    _commit(project)
    for args in ([], ["--staged"]):
        assert _data(project, *args)["groups"] == []
    git(project, "switch", "-qc", "other")
    write_file(project, "docs/new.md", "---\nid: UC-new\n---\n`UC-one` `UC-two`\n")
    first = _data(project, "--limit", "1")
    last = _data(project, "--limit", "1", "--offset", str(first["next"]))
    assert last["next"] is None and _data(project, "--staged")["groups"] == []
    assert [group["source"] for group in first["groups"] + last["groups"]] == ["UC-new", "UC-new"]
    _commit(project)
    assert _data(project)["groups"] == []
    git(project, "switch", "-q", "main")
    assert _data(project)["groups"] == []


def test_unborn_branch_reports_every_citation_as_added(repo: Path) -> None:
    write_file(repo, "docs/new.md", "---\nid: UC-new\n---\n`UC-one` `UC-one`\n")
    (group,) = _data(repo)["groups"]
    assert (group["kind"], group["count"], group["before"]) == ("added", 2, None)


def test_notices_of_both_sides_survive_strict_output_and_refusal(project: Path) -> None:
    write_file(project, "docs/new.md", "---\nid: UC-new\n---\n`UC-one` `UC-two`\n")
    write_file(project, "docs/bad.md", "---\nid: [x]\n---\n")
    result = _data(project, "--limit", "1", "--strict", code=1)
    assert result["next"] == 1 and result["notices"][0]["code"] == "DOCS_DOCUMENT_INVALID"
    with patch.object(graph_changes, "page", side_effect=ArgumentError("refused", target_files=["x"], fix="none")):
        assert _data(project, code=2)["notices"] == result["notices"]


@pytest.mark.parametrize("option", [["--refresh"], ["--check"], ["--detail", "x"]])
def test_removed_modes_are_unknown_options(project: Path, option: list[str]) -> None:
    original = _files(project)
    result = CliRunner().invoke(cli, ["docs", "graph", "changes", "-w", str(project), *option])
    assert result.exit_code == 2 and "No such option" in result.output
    assert _files(project) == original


def test_every_handle_opens_alone_across_two_namespaces(project: Path) -> None:
    write_file(project, _CONFIG, _API + _API.replace("api", "web"))
    _commit(project)
    for name in ("api", "web"):
        screen = (
            f"---\nid: UX-{name}\n---\n## Interactions\n"
            "| Trigger | Step | From | To | Target | Capability | Feedback |\n"
            "| --- | --- | --- | --- | --- | --- | --- |\n"
            f"| Open | global: menu | ready | busy | `UX-{name}` | `CAP-DOCS-document-model` | Shown |\n"
        )
        write_file(project, f"docs/packages/{name}/behavior/ux/UX-{name}.md", screen)
        old = f"---\nid: ADR-{name}\nstatus: superseded\n---\n`UX-{name}`\n"
        write_file(project, f"docs/packages/{name}/direction/decisions/ADR-{name}.md", old)

    def handles(*args: str) -> set[str]:
        data = json.loads(_run(project, *args[1:], command=args[0]))
        assert data["next"] is None
        records = next(data[key] for key in ("hops", "routes", "groups") if key in data)
        return {record["handle"] for record in records}

    listed: set[str] = set()
    for name in ("api", "web"):
        for view in ((), ("--history",), ("--namespace", name), ("--namespace", name, "--history")):
            incoming = ("paths", f"UX-{name}", "--direction", "in", *view)
            found = handles(*incoming), handles(*incoming, "--matrix", "step-element"), handles("changes", *view)
            assert all(found)
            listed |= set().union(*found)
    assert {handle[0] for handle in listed} == {"h", "m", "c"}
    for handle in listed:
        assert _detail(project, handle)["occurrences"]
    git(project, "add", "docs", _CONFIG)
    staged = handles("changes", "--staged", "--namespace", "web")
    assert staged and all(handle.startswith("c-sc-") and handle.endswith("-web") for handle in staged)
    for handle in staged:
        assert _detail(project, handle)["staged"]
        error = _detail(project, handle.replace("-web", "-nope"), code=2)["error"]
        assert error["advisory"]["target_files"] == ["HANDLE"] and "namespace" not in error["advisory"]["fix"]
        assert "docs graph changes --staged and" in error["advisory"]["fix"]
