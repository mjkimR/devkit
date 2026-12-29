from __future__ import annotations

import os
from pathlib import Path

import pytest
from docs_support.types import Write

from devkit_docs.base.errors import DuplicateIdError, UnresolvedIdError
from devkit_docs.features.documents import DocumentIndex, in_remark_store


def _doc(document_id: str, body: str = "", status: str = "active") -> str:
    return f"---\nid: {document_id}\nstatus: {status}\n---\n{body}"


@pytest.mark.contract("CAP-DOCS-document-model#location", "CAP-DOCS-document-model#index-exclusions")
def test_only_documents_under_docs_and_specs_are_indexed(workspace: Path, write: Write) -> None:
    write("docs/a.md", _doc("CAP-A-a"))
    write("specs/2026-10/20261001-b/spec.md", _doc("SPEC-b"))
    for skipped in ("README.md", "x-template.md", "x_template.md", ".hidden/c.md", "notes.txt"):
        write(f"docs/{skipped}", _doc("CAP-A-skipped"))
    write("other/d.md", _doc("CAP-A-d"))
    os.symlink(workspace / "docs/a.md", workspace / "docs/link.md")
    # Symlinked directory is skipped
    write("outside/target.md", _doc("CAP-A-target"))
    os.symlink(workspace / "outside", workspace / "docs/sym_dir")
    # Nested hidden directory is skipped
    write("docs/nested/.secret/hidden.md", _doc("CAP-A-nested-hidden"))
    write("docs/nested/visible.md", _doc("CAP-A-nested-visible"))
    index = DocumentIndex.load(workspace)
    assert [document.path for document in index.documents] == [
        "docs/a.md",
        "docs/nested/visible.md",
        "specs/2026-10/20261001-b/spec.md",
    ]


@pytest.mark.contract("CAP-DOCS-document-model#frontmatter-grammar")
def test_a_malformed_file_is_a_warning_and_the_rest_is_indexed(workspace: Path, write: Write) -> None:
    write("docs/a.md", _doc("CAP-A-a"))
    write("docs/bad.md", "---\nid: CAP-A-bad\nid: again\n---\n")
    index = DocumentIndex.load(workspace)
    assert [document.id for document in index.documents] == ["CAP-A-a"]
    (problem,) = index.problems
    assert problem.code == "DOCS_DOCUMENT_INVALID" and problem.target_files == ("docs/bad.md",)


@pytest.mark.contract("CAP-DOCS-document-model#resolution", "CAP-DOCS-document-model#uniqueness")
def test_resolve(workspace: Path, write: Write) -> None:
    write("docs/a.md", _doc("CAP-A-a"))
    write("docs/b.md", _doc("UC-dup"))
    write("docs/c.md", _doc("UC-dup"))
    index = DocumentIndex.load(workspace)
    assert index.resolve("CAP-A-a").path == "docs/a.md"
    with pytest.raises(UnresolvedIdError):
        index.resolve("CAP-A-none")
    with pytest.raises(DuplicateIdError) as caught:
        index.resolve("UC-dup")
    assert caught.value.target_files == ("docs/b.md", "docs/c.md")


@pytest.mark.contract("CAP-DOCS-document-model#reference-queries")
def test_references_in_both_directions(workspace: Path, write: Write) -> None:
    write("docs/a.md", _doc("CAP-A-a", "`UC-b` `UC-c` [UC-b]\n"))
    write("docs/b.md", _doc("UC-b", "`CAP-A-a`\n"))
    index = DocumentIndex.load(workspace)
    outgoing = index.outgoing(index.resolve("CAP-A-a"))
    assert {key: len(refs) for key, refs in outgoing.items()} == {"UC-b": 2, "UC-c": 1}
    assert list(index.incoming("UC-b")) == ["CAP-A-a"]
    assert list(index.incoming("CAP-A-a")) == ["UC-b"]


@pytest.mark.contract("CAP-DOCS-document-model#historical-documents")
def test_files_of_completed_spec_bundles_are_historical(workspace: Path, write: Write) -> None:
    write("specs/2026-10/20261001-done/spec.md", _doc("SPEC-done", status="completed"))
    write("specs/2026-10/20261001-done/plan.md", _doc("PLAN-done"))
    write("specs/2026-10/20261002-open/spec.md", _doc("SPEC-open", status="draft"))
    write("specs/2026-10/feedback/20261003-x.md", _doc("FB-x"))
    write("specs/2026-10/20261001-done/feedback/y.md", _doc("FB-y", status="open"))
    index = DocumentIndex.load(workspace)
    # Feedback has its own lifecycle: a completed bundle's feedback stays current.
    assert {document.id: index.is_historical(document) for document in index.documents} == {
        "SPEC-done": True,
        "PLAN-done": True,
        "SPEC-open": False,
        "FB-x": False,
        "FB-y": False,
    }


def test_a_completed_status_is_read_case_insensitively(workspace: Path, write: Write) -> None:
    write("specs/2026-10/20261001-done/spec.md", _doc("SPEC-done", status="Completed"))
    write("specs/2026-10/20261001-done/plan.md", _doc("PLAN-done"))
    index = DocumentIndex.load(workspace)
    assert {document.id: index.is_historical(document) for document in index.documents} == {
        "SPEC-done": True,
        "PLAN-done": True,
    }


@pytest.mark.contract("CAP-DOCS-document-model#index-exclusions")
def test_symlinked_source_directory_is_skipped(workspace: Path, write: Write) -> None:
    write("external_docs/doc.md", _doc("CAP-A-ext"))
    os.symlink(workspace / "external_docs", workspace / "docs")
    write("specs/2026-10/20261001-b/spec.md", _doc("SPEC-b"))
    index = DocumentIndex.load(workspace)
    assert [document.path for document in index.documents] == ["specs/2026-10/20261001-b/spec.md"]


@pytest.mark.contract("CAP-DOCS-document-model#index-exclusions")
def test_a_supplied_list_has_the_members_of_the_walk(workspace: Path, write: Write) -> None:
    supplied = {
        "docs/a.md": "CAP-A-a",
        "docs/.x.md": "CAP-A-hidden-file",
        "docs/.hidden/b.md": "CAP-A-hidden-directory",
        "docs/nested/.deep/c/d.md": "CAP-A-hidden-ancestor",
        "docs/README.md": "CAP-A-readme",
        "docs/remarks/r.md": "CAP-A-remark",
        "other/e.md": "CAP-A-outside",
        "specs/2026-10/20261001-b/spec.md": "SPEC-b",
    }
    for path, document_id in supplied.items():
        write(path, _doc(document_id))
    walked = DocumentIndex.load(workspace)
    listed = DocumentIndex.load(workspace, files=[workspace / path for path in supplied])
    assert [document.path for document in walked.documents] == ["docs/a.md", "specs/2026-10/20261001-b/spec.md"]
    assert listed.documents == walked.documents
    for document_id in ("CAP-A-hidden-file", "CAP-A-hidden-directory", "CAP-A-hidden-ancestor"):
        with pytest.raises(UnresolvedIdError):
            listed.resolve(document_id)


def test_walk_traversal_deterministic_order(workspace: Path, write: Write) -> None:
    write("docs/z_dir/b.md", _doc("CAP-B"))
    write("docs/z_dir/a.md", _doc("CAP-A"))
    write("docs/a_dir/b.md", _doc("CAP-C"))
    write("docs/a_dir/a.md", _doc("CAP-D"))
    from devkit_docs.features.documents.repositories.index import _files

    paths = [rel for _, rel in _files(workspace)]
    assert paths == [
        "docs/a_dir/a.md",
        "docs/a_dir/b.md",
        "docs/z_dir/a.md",
        "docs/z_dir/b.md",
    ]


_CAPABILITY = "---\nid: CAP-X-ghost\nstatus: active\n---\n# Ghost\n"


@pytest.mark.contract("CAP-DOCS-document-model#index-exclusions")
def test_remark_stores_are_never_indexed(workspace: Path, write: Write) -> None:
    write("docs/remarks/alpha/x.md", _CAPABILITY)
    write("docs/packages/pkg/remarks/alpha/y.md", "---\nid: [unclosed\n---\n")
    write("docs/packages/pkg/behavior/capabilities/z.md", _doc("CAP-P-z"))
    write("docs/a.md", _doc("CAP-A-a"))
    remarks = ["docs/remarks/alpha/x.md", "docs/packages/pkg/remarks/alpha/y.md"]
    for index in (
        DocumentIndex.load(workspace),
        DocumentIndex.load(
            workspace,
            files=[
                workspace / path for path in (*remarks, "docs/a.md", "docs/packages/pkg/behavior/capabilities/z.md")
            ],
        ),
    ):
        assert [document.path for document in index.documents] == [
            "docs/a.md",
            "docs/packages/pkg/behavior/capabilities/z.md",
        ]
        assert "CAP-X-ghost" not in index.by_id
        assert not [problem for problem in index.problems if set(problem.target_files) & set(remarks)]
        assert index.problems == []


@pytest.mark.parametrize(
    ("relative", "expected"),
    [
        ("docs/remarks/a/x.md", True),
        ("docs/packages/p/remarks/a/x.md", True),
        ("docs/behavior/capabilities/remarks/x.md", False),
        ("docs/remarksx/a.md", False),
        ("specs/remarks/a.md", False),
    ],
)
def test_in_remark_store(relative: str, expected: bool) -> None:
    assert in_remark_store(relative) is expected
