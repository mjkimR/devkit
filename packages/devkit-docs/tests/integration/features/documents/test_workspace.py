"""Read mixed workspaces from a checkout, isolated snapshots and retained Git history."""

from pathlib import Path

import pytest
import yaml
from coresupport.git import git
from coresupport.git import repo as repo
from devkit.advisory import AdvisoryError
from devkit_dist.features.search import SearchMode
from docs_support.contract import write_file
from docs_support.types import Write

from devkit_docs.features.documents import DocumentIndex
from devkit_docs.features.documents.repositories.graph_inputs import capture, load
from devkit_docs.features.documents.services.dependencies import cycle_members
from devkit_docs.features.documents.services.workspace import dependency_ready, workspace_of
from devkit_docs.features.documents.usecases.browse import ListDocumentsUseCase
from devkit_docs.features.documents.usecases.search import metadata, search_documents

_BUNDLE = "specs/2026-12/20261222-cancel"
_PATH = f"{_BUNDLE}/spec.md"
_ADAPTIVE = "---\nid: SPEC-cancel\ntitle: Cancel import\napproach: adaptive-dev\nstatus: returned\n---\n"
_PROPOSAL = "docs/work/proposals/PROP-cancel/proposal.md"
_QUEUED = """---
id: PROP-cancel
title: Cancel import
summary: Allow cancellation.
created_at: 2026-12-22
approach: unassigned
status: queued
---
## Request
Cancel import.
### Scope
Keep completed rows.
## Rationale
Imports take too long.
### Constraint
Small batches only.
"""


def _commit(root: Path) -> str:
    git(root, "add", ".")
    git(root, "commit", "-qm", "fixture")
    return git(root, "rev-parse", "HEAD").strip()


def test_returned_bundle_lookup_and_search_keep_feedback_current(workspace: Path, write: Write) -> None:
    write(_PATH, _ADAPTIVE)
    write(f"{_BUNDLE}/notes.md", "---\nid: MAT-notes\n---\n")
    write(f"{_BUNDLE}/feedback/open.md", "---\nid: FB-open\nstatus: open\n---\n")
    index = DocumentIndex.load(workspace)
    document = index.resolve("SPEC-cancel")
    assert index.is_historical_path(f"{_BUNDLE}/notes.md")
    assert index.is_historical_path(f"{_BUNDLE}/no-id.txt")
    assert not index.is_historical(index.resolve("FB-open"))
    assert not dependency_ready(index, document.id)
    assert metadata(document) == document.id
    assert not search_documents(index, document.id, mode=SearchMode.LEXICAL, kinds=(document.kind,)).hits
    hits = search_documents(index, document.id, history=True, mode=SearchMode.LEXICAL).hits
    assert hits[0].pinned and hits[0].document == document
    browse = ListDocumentsUseCase()
    assert not browse.execute(workspace, ("spec",), None, None, None, False, None, True, (), 0, 0).shown
    assert browse.execute(workspace, ("spec",), "returned", None, None, False, None, True, (), 0, 0).shown == [document]


def test_invalid_claim_cannot_hide_a_cycle_or_release_an_edge(workspace: Path, write: Write) -> None:
    write(_PATH, _ADAPTIVE.replace("status:", "depends_on: [SPEC-cancel]\nstatus:"))
    assert not cycle_members(DocumentIndex.load(workspace))
    write(f"{_BUNDLE}/envelopes/01.yaml", "invalid")
    index = DocumentIndex.load(workspace)
    assert index.problems[0].target_files == (_PATH,)
    assert cycle_members(index) == {"SPEC-cancel"}
    assert not index.is_historical_path(_PATH)
    assert not dependency_ready(index, "SPEC-cancel")


def test_history_uses_exact_snapshot_even_for_non_document_records(repo: Path) -> None:
    write_file(repo, _PATH, _ADAPTIVE)
    _commit(repo)
    decision = write_file(repo, f"{_BUNDLE}/decisions/01-gate-plan-accept.yaml", "invalid")
    git(repo, "add", ".")
    decision.unlink()
    before, staged = capture(repo, staged=True)
    assert load(repo, before)[0].is_historical_path(_PATH)
    assert not load(repo, staged)[0].is_historical_path(_PATH)
    assert DocumentIndex.load(repo).is_historical_path(_PATH)


def test_reserved_record_bytes_change_snapshot_identity(repo: Path) -> None:
    write_file(repo, _PATH, _ADAPTIVE)
    _commit(repo)
    record = write_file(repo, f"{_BUNDLE}/envelopes/review-01.yaml", "one")
    original = capture(repo, staged=False)[1].identity
    record.write_text("two")
    assert capture(repo, staged=False)[1].identity != original
    record.write_bytes(b"\xff")
    with pytest.raises(AdvisoryError, match="not UTF-8") as error:
        capture(repo, staged=False)
    assert error.value.code == "DOCS_GRAPH_SNAPSHOT"


def test_history_only_hides_registered_namespaces(workspace: Path, write: Write) -> None:
    write(_PATH, _ADAPTIVE.replace("status:", "namespace: api\nstatus:"))
    assert not DocumentIndex.load(workspace).is_historical_path(_PATH)
    write(".devkit/config.toml", '[[tool.docs.namespaces]]\nname = "api"\npath = "src/api"\n')
    assert DocumentIndex.load(workspace).is_historical_path(_PATH)


def test_only_a_unique_valid_completion_can_release_a_dependency(workspace: Path, write: Write) -> None:
    for state in ("paused", "active", "returned", "completed"):
        write(_PATH, _ADAPTIVE.replace("returned", state))
        assert dependency_ready(DocumentIndex.load(workspace), "SPEC-cancel") == (state == "completed")
    write("docs/other.md", "---\nid: SPEC-other\naliases: [SPEC-cancel]\n---\n")
    index = DocumentIndex.load(workspace)
    assert workspace_of(index, index.resolve("SPEC-cancel")).kind == "invalid"
    assert not index.is_historical_path(_PATH)
    assert not dependency_ready(index, "SPEC-cancel")
    write("docs/other.md", "---\nid: SPEC-cancel\nstatus: completed\n---\n")
    assert not dependency_ready(DocumentIndex.load(workspace), "SPEC-cancel")


def test_task_and_link_conflicts_never_enter_the_queue(workspace: Path, write: Write) -> None:
    for field in ("task: {}", "task_id: old", "task_context: null", "links: 42", "links: ['']"):
        write(_PROPOSAL, _QUEUED.replace("status: queued", f"status: queued\n{field}"))
        index = DocumentIndex.load(workspace)
        assert index.workspaces[_PROPOSAL].kind == "invalid"
        assert index.problems


def test_missing_approach_does_not_release_a_transfer(repo: Path) -> None:
    anchor = write_file(repo, _PATH, _ADAPTIVE.replace("returned", "completed"))
    pickup = write_file(repo, f"{_BUNDLE}/pickup.yaml", "proposal: PROP-cancel\n")
    _commit(repo)
    anchor.write_text(anchor.read_text().replace("approach: adaptive-dev\n", ""))
    assert not dependency_ready(DocumentIndex.load(repo), "SPEC-cancel")
    pickup.unlink()
    assert not dependency_ready(DocumentIndex.load(repo), "SPEC-cancel")


@pytest.mark.parametrize(
    ("original", "placement"),
    [
        (_PROPOSAL, {}),
        (_PROPOSAL, {"milestone": None}),
        ("docs/proposals/PROP-cancel/proposal.md", {"milestone": "MS-old"}),
    ],
)
def test_transferred_completion_requires_original_request_and_reachable_verification(
    repo: Path, original: str, placement: dict[str, str | None]
) -> None:
    text = _QUEUED
    if placement.get("milestone"):
        text = text.replace("status: queued", f"status: queued\nmilestone: {placement['milestone']}")
    proposal = write_file(repo, original, text)
    source = _commit(repo)
    proposal.unlink()
    write_file(repo, _PATH, _ADAPTIVE.replace("returned", "completed"))
    index = DocumentIndex.load(repo)
    assert not dependency_ready(index, "SPEC-cancel")
    record = {
        "proposal": "PROP-cancel",
        "aliases": [],
        "source": source,
        "namespace": "global",
        "task": {"task_id": "cancel", "approach": "adaptive-dev", "origin": "/adaptive-dev"},
        "project": "demo",
        "goal": "Cancel import.\n### Scope\nKeep completed rows.",
        "rationale": "Imports take too long.\n### Constraint\nSmall batches only.",
        "links": [],
        "priority": None,
        **placement,
        "paths": {"proposal.md": "spec.md"},
        "outcome": "Cancellation works.",
        "verification": "checks/import.md",
    }
    pickup = write_file(repo, f"{_BUNDLE}/pickup.yaml", yaml.safe_dump(record))
    _commit(repo)
    assert not dependency_ready(index, "SPEC-cancel")
    proof = write_file(repo, f"{_BUNDLE}/checks/import.md", "Import stopped before inserting any rows.")
    assert dependency_ready(index, "SPEC-cancel")
    for change in (
        {"source": "0" * 40},
        {"goal": "Load faster."},
        {"rationale": "Something else."},
        {"priority": "low"},
        {"milestone": "MS-wrong"},
        {"paths": {"proposal.md": "spec.md", "other.md": 4}},
        {"outcome": ""},
        {"verification": "../spec.md"},
    ):
        pickup.write_text(yaml.safe_dump(record | change), encoding="utf-8")
        assert not dependency_ready(index, "SPEC-cancel"), change
    pickup.write_text(yaml.safe_dump(record), encoding="utf-8")
    proof.unlink()
    proof.symlink_to(repo / _PATH)
    assert not dependency_ready(index, "SPEC-cancel")
    pickup.unlink()
    assert not dependency_ready(index, "SPEC-cancel")
