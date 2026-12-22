"""Rebuild interaction evidence from the exact inputs of a citation comparison."""

from __future__ import annotations

from dataclasses import asdict
from pathlib import Path

import pytest
from coresupport.git import git
from coresupport.git import repo as repo
from devkit_core.base.errors import ArgumentError
from docs_support.contract import write_file

from devkit_docs.features.documents.models.content import Occurrence
from devkit_docs.features.documents.models.graph import View
from devkit_docs.features.documents.repositories.graph_inputs import Snapshot, capture, load
from devkit_docs.features.documents.services.content import interactions
from devkit_docs.features.documents.services.matrix import detail, matrix
from devkit_docs.features.documents.usecases.graph import project
from devkit_docs.features.documents.usecases.graph_changes import GraphChangesUseCase

_VIEW = View()
_SEED = "UX-read-supporting-artifact"
_TARGET = "docs/artifact.md"
_STEP = "docs/read.md"
_FIRST = "docs/browse.md"
_SECOND = "docs/relations.md"
_MOVED = "docs/moved.md"


def _rows(root: Path, snapshot: Snapshot) -> tuple[Occurrence, ...]:
    index, namespaces = load(root, snapshot)
    return interactions(index, project(index, _VIEW, files=snapshot.files, namespaces=namespaces), snapshot.files)


def _source(identifier: str, feedback: str) -> str:
    return (
        f"---\nid: {identifier}\n---\n## 4. Interactions\n\n"
        "| Trigger | Step | From | To | Target | Capability | Feedback |\n"
        "| --- | --- | --- | --- | --- | --- | --- |\n"
        f"| Open supporting file | `UC-read-formal-document` 5 | populated | loading | `{_SEED}` | "
        f"`CAP-VIEW-repository-viewer` | {feedback} |\n"
    )


@pytest.mark.parametrize("change", ["delete", "move", "step"])
def test_captured_content_ignores_the_disk_and_rejects_old_evidence(repo: Path, change: str) -> None:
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

    report, _ = GraphChangesUseCase().execute(repo, _VIEW)
    changed = {"delete": {("removed", _FIRST)}, "move": {("removed", _FIRST), ("added", _MOVED)}, "step": set()}
    assert {(group["kind"], group["source_path"]) for group in report["groups"]} == changed[change]
    head, candidate = capture(repo, staged=False)
    # A stray filesystem read during projection must not affect either captured snapshot.
    write_file(repo, _STEP, "")
    old, rows = _rows(repo, head), _rows(repo, candidate)
    assert {row.path for row in old} == {_FIRST, _SECOND}
    paths = {_SECOND} if change == "delete" else {_SECOND, _MOVED if change == "move" else _FIRST}
    assert {row.path for row in rows} == paths
    verb = "Choose" if change == "step" else "Select"
    for row in rows:
        (binding,) = row.steps
        assert binding.text and verb in binding.text

    for name in ("element-action", "step-element"):
        args = (_SEED, _TARGET, "in", name, 0, 50)
        listing = matrix(rows, *args)
        assert listing["total"] == len(paths)
        by_path = {row.path: asdict(row) for row in rows}
        for route in listing["routes"]:
            handle = route["handle"]
            page = detail(rows, handle, 0, 50)
            assert page["occurrences"] == [by_path.pop(route["path"])]
        assert not by_path
        old_routes = matrix(old, *args)["routes"]
        assert len(old_routes) == 2
        for route in old_routes:
            if change == "step" or route["path"] == _FIRST:
                with pytest.raises(ArgumentError):
                    detail(rows, route["handle"], 0, 50)
