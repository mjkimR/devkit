"""Capture real Git trees, alternate indexes and untracked inputs independently of projection."""

from __future__ import annotations

import os
from pathlib import Path
from unittest.mock import patch

import pytest
from devkit.advisory import AdvisoryError
from devkit_core.core import GitError, run_git

from devkit_docs.features.documents.repositories import graph_inputs
from devkit_docs.features.documents.repositories.graph_inputs import capture


@pytest.fixture
def repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "DEVKIT_GIT_INDEX_FILE"):
        monkeypatch.delenv(name, raising=False)
    run_git(tmp_path, "init", "-q", "-b", "main")
    run_git(tmp_path, "config", "user.name", "Test")
    run_git(tmp_path, "config", "user.email", "test@example.com")
    run_git(tmp_path, "config", "commit.gpgSign", "false")
    (tmp_path / "docs").mkdir()
    (tmp_path / ".devkit").mkdir()
    return tmp_path


def _commit(repo: Path) -> None:
    run_git(repo, "add", "-f", ".")
    run_git(repo, "commit", "--allow-empty", "-qm", "snapshot")


def test_ordinary_membership_and_order_on_all_sides(repo: Path) -> None:
    expected = {"docs/z.md": "z\n", "docs/a/child.md": "child", "specs/tab\tand\nnewline.md": "text"}
    for name, content in expected.items():
        path = repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
    for name in (
        "docs/README.md",
        "docs/kind-template.md",
        "docs/kind_template.md",
        "docs/.hidden.md",
        "docs/.dir/hidden.md",
        "docs/remarks/ignored.md",
        "docs/packages/pkg/remarks/ignored.md",
        "other.md",
    ):
        path = repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"\xff")
    (repo / "docs/link.md").symlink_to("z.md")
    (repo / "docs/symlink").symlink_to("a", target_is_directory=True)
    _commit(repo)
    index = repo / ".git/index"
    original = index.read_bytes()
    with patch.object(graph_inputs, "run_git", wraps=run_git) as git:
        head, staged = capture(repo, True)
        assert sum(call.args[1] == "cat-file" for call in git.call_args_list) == 2
    assert (head, staged) == capture(repo, True)
    baseline, working = capture(repo, False)
    assert baseline == head
    for side in (head, staged, working):
        assert list(side.files.items()) == list(expected.items())
        assert side.config is None
    assert index.read_bytes() == original
    _commit(repo)
    assert capture(repo, False)[0].identity != head.identity


def test_unborn_and_untracked(repo: Path) -> None:
    empty = repo / "docs/empty.md"
    empty.touch()
    run_git(repo, "add", "docs/empty.md")
    (repo / "docs/untracked.md").write_text("new")
    head, staged = capture(repo, True)
    assert head.files == {} and head.config is None
    assert staged.files == {"docs/empty.md": ""}
    baseline, working = capture(repo, False)
    assert baseline == head
    assert working.files == {"docs/empty.md": "", "docs/untracked.md": "new"}


def test_temporary_commit_index_isolates_settings_and_documents(repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    config = repo / ".devkit/config.toml"
    source = repo / "docs/source.md"
    for path in (config, source):
        path.write_text("committed")
    _commit(repo)
    normal = repo / ".git/index"
    temporary = repo / ".git/temporary-index"
    temporary.write_bytes(normal.read_bytes())
    for path in (config, source):
        path.write_text("staged")
    run_git(repo, "add", "-u", index=str(temporary))
    for path in (config, source):
        path.write_text("working")
    before = normal.read_bytes(), temporary.read_bytes()
    monkeypatch.setenv("DEVKIT_GIT_INDEX_FILE", str(temporary))
    head, staged = capture(repo, True)
    _, working = capture(repo, False)
    for side, expected in ((head, "committed"), (staged, "staged"), (working, "working")):
        assert side.files == {"docs/source.md": expected}
        assert side.config == expected
    assert before == (normal.read_bytes(), temporary.read_bytes())
    assert config.read_text() == source.read_text() == "working"
    config.unlink()
    changed = capture(repo, False)[1]
    assert changed.config is None and changed.identity != working.identity
    assert capture(repo, True)[1] == staged
    monkeypatch.setenv("GIT_INDEX_FILE", str(normal))
    assert capture(repo, True)[1].config == "committed"
    monkeypatch.delenv("GIT_INDEX_FILE")
    temporary.unlink()
    with pytest.raises(AdvisoryError, match="staged index"):
        capture(repo, True)


@pytest.mark.parametrize("born", [False, True])
def test_intent_to_add_is_not_an_empty_blob(repo: Path, born: bool) -> None:
    if born:
        _commit(repo)
    (repo / "docs/new.md").write_text("not staged")
    run_git(repo, "add", "-N", "docs/new.md")
    with pytest.raises(AdvisoryError, match="intent-to-add"):
        capture(repo, True)


def test_unmerged_index(repo: Path) -> None:
    (repo / "docs/source.md").write_text("base")
    _commit(repo)
    blob = run_git(repo, "rev-parse", "HEAD:docs/source.md").strip()
    run_git(repo, "update-index", "--force-remove", "docs/source.md")
    run_git(repo, "update-index", "--index-info", input=b"100644 " + blob + b" 2\tdocs/source.md\n")
    with pytest.raises(AdvisoryError, match="conflict"):
        capture(repo, True)


@pytest.mark.parametrize("operation", ["scandir", "lstat", "read_bytes"])
def test_persistent_read_error_is_never_an_empty_snapshot(repo: Path, operation: str) -> None:
    (repo / "docs/source.md").write_text("valid")
    _commit(repo)
    with patch.object(os if operation == "scandir" else Path, operation, side_effect=PermissionError("denied")):
        for _ in range(2):
            with pytest.raises(AdvisoryError, match="working tree") as error:
                capture(repo, False)
            assert error.value.code == "DOCS_GRAPH_SNAPSHOT"
            assert error.value.exit_code == 2 and error.value.fix


@pytest.mark.parametrize("staged", [False, True])
def test_missing_blob_never_uses_the_working_copy(repo: Path, staged: bool) -> None:
    path = repo / "docs/source.md"
    path.write_text("committed")
    _commit(repo)
    if staged:
        path.write_text("only staged")
        run_git(repo, "add", "docs/source.md")
    oid = run_git(repo, "rev-parse", ":docs/source.md").strip().decode()
    (repo / ".git/objects" / oid[:2] / oid[2:]).unlink()
    with pytest.raises(AdvisoryError, match="staged index" if staged else "HEAD") as error:
        capture(repo, staged)
    assert error.value.code == "DOCS_GRAPH_SNAPSHOT"


def test_git_failure_is_not_an_unborn_branch(repo: Path) -> None:
    with (
        patch.object(graph_inputs, "run_git_result", side_effect=GitError("cannot resolve HEAD")),
        pytest.raises(AdvisoryError, match="HEAD") as error,
    ):
        capture(repo, False)
    assert error.value.code == "DOCS_GRAPH_SNAPSHOT"


def test_requires_top_level(repo: Path) -> None:
    with pytest.raises(AdvisoryError, match="top level"):
        capture(repo / "docs", False)


def test_absent_default_index_is_only_valid_before_first_commit(repo: Path) -> None:
    assert capture(repo, True)[1].files == {}
    (repo / "docs/old.md").write_text("committed")
    _commit(repo)
    run_git(repo, "rm", "--cached", "docs/old.md")
    assert capture(repo, True)[1].files == {}
    (repo / ".git/index").unlink()
    with pytest.raises(AdvisoryError, match="staged index"):
        capture(repo, True)


def test_newline_normalization_preserves_byte_identity(repo: Path) -> None:
    source = repo / "docs/source.md"
    source.write_bytes(b"one\r\ntwo\rthree\n")
    _commit(repo)
    head, staged = capture(repo, True)
    _, working = capture(repo, False)
    assert head.files == staged.files == working.files == {"docs/source.md": source.read_text()}
    source.write_bytes(b"one\ntwo\nthree\n")
    _, changed = capture(repo, False)
    assert changed.files == working.files
    assert changed.identity != working.identity


def test_intent_to_add_can_replace_a_tracked_file(repo: Path) -> None:
    path = "docs/again.md"
    (repo / path).write_text("committed")
    _commit(repo)
    run_git(repo, "rm", "--cached", path)
    run_git(repo, "add", "-N", path)
    with pytest.raises(AdvisoryError, match="intent-to-add"):
        capture(repo, True)


def test_graph_ignores_unrelated_files_and_previous_locations(repo: Path) -> None:
    current = "docs/behavior/capabilities/app/CAP-A-one.md"
    previous = "docs/steering/glossary.yaml"
    path = repo / current
    path.parent.mkdir(parents=True)
    path.write_text("---\nid: CAP-A-one\n---\n")
    _commit(repo)
    baseline = [capture(repo, staged)[1].identity for staged in (False, True)]
    register = repo / previous
    register.parent.mkdir()
    register.write_bytes(b"\xff")
    run_git(repo, "add", previous)
    for staged in (False, True):
        with patch.object(os, "scandir", wraps=os.scandir) as scan:
            head, candidate = capture(repo, staged)
        assert register.parent not in [call.args[0] for call in scan.call_args_list]
        assert not graph_inputs.load(repo, head)[0].problems
        assert previous not in candidate.files
        assert not graph_inputs.load(repo, candidate)[0].problems
        assert candidate.identity == baseline[int(staged)]


@pytest.mark.parametrize("staged", [False, True])
def test_previous_paths_are_read_only_in_the_committed_baseline(repo: Path, staged: bool) -> None:
    old = "docs/proposals/PROP-first/proposal.md"
    current = "docs/work/proposals/PROP-first/proposal.md"
    payload = "---\nid: PROP-first\nstatus: draft\ndepends_on: [PROP-other]\n---\n"
    (repo / old).parent.mkdir(parents=True)
    (repo / old).write_text(payload)
    _commit(repo)
    (repo / current).parent.mkdir(parents=True)
    (repo / current).write_text(payload)
    run_git(repo, "add", current)
    head, candidate = capture(repo, staged)
    for side, expected in ((head, old), (candidate, current)):
        index, _ = graph_inputs.load(repo, side)
        owner = index.resolve("PROP-first")
        assert owner.path == expected
        assert not owner.issues
        assert index.workspaces[expected].kind == "formal"
        [ref] = owner.references
        assert (ref.path, ref.target) == (expected, "PROP-other")
    assert old not in candidate.files


@pytest.mark.parametrize("root", ["docs", "docs/packages/api"])
@pytest.mark.parametrize("archive", ["roadmap/_archive", "work/roadmap/_archive", "_archive/roadmap"])
def test_previous_milestone_archive_is_pinned_only(repo: Path, root: str, archive: str) -> None:
    (repo / ".devkit/config.toml").write_text('[[tool.docs.namespaces]]\nname = "api"\npath = "api"\n')
    path = f"{root}/{archive}/MS-old.md"
    (repo / path).parent.mkdir(parents=True)
    (repo / path).write_text("---\nid: MS-old\nstatus: done\naliases: [MS-former]\n---\n")
    _commit(repo)
    head, staged = capture(repo, True)
    baseline, working = capture(repo, False)
    assert head == baseline
    index, _ = graph_inputs.load(repo, head)
    milestone = index.resolve("MS-former")
    assert milestone.path == path and index.is_historical(milestone)
    assert path not in staged.files and path not in working.files
