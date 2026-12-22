"""Rebuild interaction evidence from the exact inputs of a citation refresh."""

from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

import pytest
from coresupport.git import git
from coresupport.git import repo as repo
from devkit_core.base.errors import ArgumentError
from docs_support.contract import write_file

from devkit_docs.features.documents.models.graph import View
from devkit_docs.features.documents.repositories import graph_cache
from devkit_docs.features.documents.repositories.graph_inputs import Snapshot, capture
from devkit_docs.features.documents.repositories.graph_projection import Projection
from devkit_docs.features.documents.services.content import interactions
from devkit_docs.features.documents.services.matrix import detail, matrix
from devkit_docs.features.documents.services.namespaces import namespace_resolver, require
from devkit_docs.features.documents.usecases.graph_changes import GraphChangesUseCase

_VIEW = View()
_SEED = "UX-read-supporting-artifact"
_TARGET = "docs/artifact.md"
_STEP = "docs/read.md"
_FIRST = "docs/browse.md"
_SECOND = "docs/relations.md"
_MOVED = "docs/moved.md"


def _projection(root: Path, snapshot: Snapshot) -> Projection:
    return Projection(root, snapshot.files, snapshot.config, namespace_resolver, require)


def _source(identifier: str, feedback: str) -> str:
    return (
        f"---\nid: {identifier}\n---\n## 4. Interactions\n\n"
        "| Trigger | Step | From | To | Target | Capability | Feedback |\n"
        "| --- | --- | --- | --- | --- | --- | --- |\n"
        f"| Open supporting file | `UC-read-formal-document` 5 | populated | loading | `{_SEED}` | "
        f"`CAP-VIEW-repository-viewer` | {feedback} |\n"
    )


@pytest.mark.parametrize("change", ["delete", "move", "step"])
def test_refresh_matches_clean_content_and_rejects_old_evidence(repo: Path, change: str) -> None:
    write_file(repo, ".devkit/.gitignore", "/transient/\n")
    (repo / ".devkit/transient").mkdir()
    write_file(repo, _TARGET, f"---\nid: {_SEED}\n---\n")
    write_file(repo, "docs/viewer.md", "---\nid: CAP-VIEW-repository-viewer\n---\n")
    step = "---\nid: UC-read-formal-document\n---\n## 2. Main Success Scenario\n\n5. Select a supporting file.\n"
    write_file(repo, _STEP, step)
    first = _source("UX-browse-formal-documents", "Path/source context")
    write_file(repo, _FIRST, first)
    second = _source("UX-formal-document-relations", "Parent-relative path and selected source retained")
    write_file(repo, _SECOND, second)
    git(repo, "add", ".")
    git(repo, "commit", "-qm", "two incoming routes")

    if change == "delete":
        write_file(repo, _FIRST, first.rsplit("\n", 2)[0] + "\n")
    elif change == "move":
        (repo / _FIRST).rename(repo / _MOVED)
    else:
        write_file(repo, _STEP, step.replace("Select", "Choose"))

    report, _ = GraphChangesUseCase().execute(repo, _VIEW, refresh=True)
    if change == "step":
        assert report["groups"] == []  # The citation facts did not change.
    head, candidate = capture(repo, staged=False)
    cache = repo / ".devkit/transient/docs/document-graph.json"
    payload = json.loads(cache.read_bytes())["payload"]
    assert payload.keys() == {"key", "nodes", "edges"}
    assert payload["key"]["schema"] == 1
    assert {edge["relation"] for edge in payload["edges"]} == {"REFERENCES"}
    baseline = graph_cache.load(repo, head.identity)
    assert baseline is not None
    # A stray filesystem read during projection must not affect either captured snapshot.
    write_file(repo, _STEP, "")
    previous = _projection(repo, head)
    current = _projection(repo, candidate)
    clean = _projection(repo, candidate)
    assert baseline == previous.full()
    updated = current.incremental(previous, baseline)
    old = interactions(previous.index, previous.select(baseline, _VIEW), head.files)
    rows = interactions(current.index, current.select(updated, _VIEW), candidate.files)
    expected = interactions(clean.index, clean.select(clean.full(), _VIEW), candidate.files)
    assert rows == expected
    assert {row.path for row in old} == {_FIRST, _SECOND}
    paths = {_SECOND} if change == "delete" else {_SECOND, _MOVED if change == "move" else _FIRST}
    assert {row.path for row in rows} == paths
    verb = "Choose" if change == "step" else "Select"
    for row in rows:
        (binding,) = row.steps
        assert binding.text and verb in binding.text

    for name in ("element-action", "step-element"):
        args = (_SEED, _TARGET, "in", name, 0, 50)
        listing = matrix(_VIEW, rows, *args)
        assert listing == matrix(_VIEW, expected, *args)
        assert listing["total"] == len(paths)
        by_path = {row.path: asdict(row) for row in rows}
        for route in listing["routes"]:
            handle = route["handle"]
            page = detail(_VIEW, rows, handle, 0, 50)
            assert page == detail(_VIEW, expected, handle, 0, 50)
            assert page["occurrences"] == [by_path.pop(route["path"])]
        assert not by_path
        old_routes = matrix(_VIEW, old, *args)["routes"]
        assert len(old_routes) == 2
        for route in old_routes:
            if change == "step" or route["path"] == _FIRST:
                with pytest.raises(ArgumentError):
                    detail(_VIEW, rows, route["handle"], 0, 50)
