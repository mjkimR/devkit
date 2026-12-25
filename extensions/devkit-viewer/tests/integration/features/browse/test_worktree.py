from __future__ import annotations

from pathlib import Path

import pytest
from viewer_fixtures import MakeRepo, git

from devkit_viewer.features.browse.models.errors import ReadError
from devkit_viewer.features.browse.repositories.worktree import WorkingTreeReader, check_path


@pytest.fixture
def repo(make_repo: MakeRepo) -> Path:
    return make_repo("alpha", {"docs/a.md": "committed\n"})


def test_tree_and_blob_read_saved_uncommitted_and_untracked_files(repo: Path) -> None:
    (repo / "docs/a.md").write_text("saved edit\n")
    (repo / "docs/new.md").write_text("untracked\n")
    reader = WorkingTreeReader(repo)
    assert reader.blob("docs/a.md") == b"saved edit\n"
    assert {item.path for item in reader.tree("docs")} == {"docs/a.md", "docs/new.md"}


def test_branch_reports_checkout_and_detached_head(repo: Path) -> None:
    reader = WorkingTreeReader(repo)
    assert reader.branch() == "main"
    git(repo, "switch", "-q", "--detach", "HEAD")
    assert WorkingTreeReader(repo).branch() == "HEAD"


@pytest.mark.parametrize(
    "path", ["../outside", "docs/../outside", "./docs", "/docs", "docs//a.md", "docs\\a.md", ".git/config"]
)
def test_invalid_repository_paths(path: str) -> None:
    with pytest.raises(ReadError) as caught:
        check_path(path)
    assert (caught.value.status, caught.value.code) == (400, "VIEWER_PATH_INVALID")


def test_missing_paths_return_stable_error(repo: Path) -> None:
    with pytest.raises(ReadError) as caught:
        WorkingTreeReader(repo).blob("docs/missing.md")
    assert (caught.value.status, caught.value.code) == (404, "VIEWER_PATH_NOT_FOUND")


def test_recursive_tree_uses_metadata_and_excludes_symlinks_and_git(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    nested = repo / "docs/sub/feedback"
    nested.mkdir(parents=True)
    (nested / "issue.md").write_text("feedback")
    (nested / ".git").mkdir()
    (nested / ".git/secret").write_text("hidden")
    (nested / "outside").symlink_to(repo.parent, target_is_directory=True)
    (repo / "docs/alias.md").symlink_to(repo / "docs/a.md")

    def refuse_content(*args: object, **kwargs: object) -> None:
        raise AssertionError("recursive metadata must not read file bodies")

    monkeypatch.setattr(Path, "read_bytes", refuse_content)
    monkeypatch.setattr(Path, "read_text", refuse_content)
    items = WorkingTreeReader(repo).tree("docs", recursive=True)
    assert {item.path for item in items} == {"docs/a.md", "docs/sub", "docs/sub/feedback", "docs/sub/feedback/issue.md"}
    assert next(item.size for item in items if item.path.endswith("issue.md")) == 8
    with pytest.raises(ReadError) as caught:
        WorkingTreeReader(repo).tree("docs/sub/feedback/outside", recursive=True)
    assert caught.value.code == "VIEWER_PATH_NOT_FOUND"


@pytest.mark.parametrize("path", ["../outside", ".git", "docs/../.git", "/docs"])
def test_recursive_tree_rejects_invalid_paths(repo: Path, path: str) -> None:
    with pytest.raises(ReadError) as caught:
        WorkingTreeReader(repo).tree(path, recursive=True)
    assert caught.value.code == "VIEWER_PATH_INVALID"


def test_dashboard_reads_only_candidate_frontmatter(repo: Path) -> None:
    files = {
        "docs/roadmap/MS-other.md": "ignore",
        "docs/proposals/PROP-old/proposal.md": "ignore",
        "docs/work/roadmap/MS-a.md": "---\nid: MS-a\nstatus: active\n---\nBODY MUST NOT APPEAR\n",
        "docs/work/roadmap/README.md": "ignore",
        "docs/work/roadmap/nested/MS-b.md": "ignore",
        "docs/work/proposals/PROP-a/proposal.md": "---\nid: PROP-a\n---\nproposal body",
        "docs/work/proposals/PROP-a/plan.md": "ignore",
        "specs/month/unit/feedback/deep/a.md": "---\nid: FB-a\nseverity: critical\n---\nfeedback body",
        "specs/month/unit/feedback/README.md": "ignore",
        "docs/decisions/materials/feedback/plain.md": "# No frontmatter\nbody",
    }
    for path, content in files.items():
        target = repo / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content)
    (repo / "docs/work/roadmap/MS-alias.md").symlink_to(repo / "docs/work/roadmap/MS-a.md")
    reader = WorkingTreeReader(repo)
    milestones = reader.dashboard_headers("milestones")
    assert milestones == {
        "items": [
            {
                "path": "docs/work/roadmap/MS-a.md",
                "content": "---\nid: MS-a\nstatus: active\n---\n",
                "encoding": "utf-8",
            }
        ],
        "errors": [],
    }
    proposals = reader.dashboard_headers("proposals")
    assert "proposal body" not in str(proposals)
    assert "PROP-a" in str(proposals)
    assert "PROP-old" not in str(proposals)
    feedback = reader.dashboard_headers("feedback")
    assert "feedback body" not in str(feedback)
    assert "FB-a" in str(feedback)
    assert "README" not in str(feedback)
    assert "docs/decisions/materials/feedback/plain.md" in str(feedback)
    with pytest.raises(ReadError) as caught:
        reader.dashboard_headers("../outside")
    assert caught.value.code == "VIEWER_PATH_INVALID"


def test_dashboard_header_errors_and_absent_roots(repo: Path) -> None:
    reader = WorkingTreeReader(repo)
    assert reader.dashboard_headers("milestones") == {"items": [], "errors": []}
    folder = repo / "docs/work/roadmap"
    folder.mkdir(parents=True)
    (folder / "MS-bad.md").write_text("---\nid: broken\n")
    result = reader.dashboard_headers("milestones")
    assert result["items"] == []
    assert "unterminated YAML frontmatter" in str(result["errors"])
    with pytest.raises(ReadError):
        reader.frontmatter("../outside")


def test_frontmatter_does_not_decode_body(repo: Path) -> None:
    target = repo / "docs/a.md"
    target.write_bytes(b"---\r\nid: MS-a\r\n---\r\n\xff\xfe")
    assert WorkingTreeReader(repo).frontmatter("docs/a.md") == "---\r\nid: MS-a\r\n---\r\n"
    target.write_bytes(b"# Title\n\xff\xfe")
    assert WorkingTreeReader(repo).frontmatter("docs/a.md") == ""


@pytest.mark.parametrize(
    ("raw", "envelope"),
    [
        (b"\xef\xbb\xbf---\nid: MS-a\n---\nbody\n", "---\nid: MS-a\n---\n"),
        (b"--- \nid: MS-a\n--- \nbody\n", "---\nid: MS-a\n---\n"),
        (b"---\nid: MS-a\n...\nbody\n", "---\nid: MS-a\n---\n"),
        (b"---\n---\nbody\n", "---\n---\n"),
        (b" ---\nid: MS-a\n---\n", ""),
        (b"---\xc2\xa0\nid: MS-a\n---\xc2\xa0\nbody\n", "---\nid: MS-a\n---\n"),
        (b"---\nid: MS-a\n...\xe2\x80\x83\nbody\n", "---\nid: MS-a\n---\n"),
    ],
)
def test_frontmatter_follows_the_core_grammar(repo: Path, raw: bytes, envelope: str) -> None:
    (repo / "docs/a.md").write_bytes(raw)
    assert WorkingTreeReader(repo).frontmatter("docs/a.md") == envelope


def test_dashboard_lists_a_milestone_core_accepts(repo: Path) -> None:
    folder = repo / "docs/work/roadmap"
    folder.mkdir(parents=True)
    (folder / "MS-bom.md").write_bytes(b"\xef\xbb\xbf--- \nid: MS-bom\n...\n")
    result = WorkingTreeReader(repo).dashboard_headers("milestones")
    assert result == {
        "items": [{"path": "docs/work/roadmap/MS-bom.md", "content": "---\nid: MS-bom\n---\n", "encoding": "utf-8"}],
        "errors": [],
    }


@pytest.mark.parametrize(
    "archive",
    [
        "docs/_archive/work/roadmap",
        "docs/packages/other/_archive/work/roadmap",
        "docs/packages/app/_archive/work/roadmap",
    ],
)
@pytest.mark.parametrize("status", ["done", "dropped"])
def test_dashboard_archive_and_nested_detail(repo: Path, status: str, archive: str) -> None:
    path = f"{archive}/MS-{status}.md"
    target = repo / path
    target.parent.mkdir(parents=True)
    header = f"---\nid: MS-{status}\nstatus: {status}\n---\n"
    target.write_text(header + "# Retained detail\n")
    nested = target.parent / "year/MS-ignore.md"
    nested.parent.mkdir()
    nested.write_text("ignore unrelated nesting")
    reader = WorkingTreeReader(repo)
    assert reader.dashboard_headers("milestones") == {
        "items": [{"path": path, "content": header, "encoding": "utf-8"}],
        "errors": [],
    }
    assert reader.blob(path) == target.read_bytes()
    assert path in {item.path for item in reader.tree(archive)}


@pytest.mark.contract("CAP-VIEW-repository-viewer#bytes-and-formats")
def test_formal_documents_and_parent_artifacts_use_existing_byte_and_guard_contract(repo: Path) -> None:
    # The reader is path-agnostic across formal areas and docs roots; this level keeps one representative:
    # an OPS parent with artifacts under the default docs root.
    import base64

    from devkit_viewer.features.browse.models.repository import Repository
    from devkit_viewer.features.browse.usecases.read import ReadRepositoryUseCase

    prefix = "OPS"
    directory = "operations"
    docs_root = "docs"
    area_root = f"{docs_root}/{directory}"
    parent = f"{area_root}/{prefix}-example.md"
    support = f"{area_root}/{prefix}-example/artifacts"
    artifact = f"{support}/data.csv"
    image = f"{support}/chart.png"
    values = {
        parent: f"---\nid: {prefix}-example\n---\n# Example\n".encode(),
        artifact: b"a,b\n1,2\n",
        image: bytes([137, 80, 78, 71, 255, 0]),
    }
    for path, data in values.items():
        target = repo / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    reader = WorkingTreeReader(repo)
    assert set(values) <= {item.path for item in reader.tree(docs_root, recursive=True)}
    usecase = ReadRepositoryUseCase()
    repository = Repository(id="formal", root=repo)
    for path, data in values.items():
        payload = usecase.execute(repository, "blob", path)
        assert payload["encoding"] == "base64"
        content = payload["content"]
        assert isinstance(content, str)
        assert base64.b64decode(content) == data
    (repo / (artifact + ".alias")).symlink_to(repo / artifact)
    for path in [artifact + ".alias", f"{docs_root}/{directory}/{prefix}-old/artifacts/data.csv"]:
        with pytest.raises(ReadError) as caught:
            usecase.execute(repository, "blob", path)
        assert caught.value.status == 404
    with pytest.raises(ReadError) as caught:
        usecase.execute(repository, "blob", f"{docs_root}/{directory}/../secret")
    assert caught.value.status == 400
