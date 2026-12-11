"""``devkit codex fingerprint`` over real Git workspaces (AC-10, AC-11)."""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest
from click.testing import CliRunner
from devkit_dispatch.features.codex.models.errors import CodexGitFailedError
from devkit_dispatch.features.codex.repositories.fingerprint import NOT_GIT, workspace_fingerprint
from devkit_dist.cli import cli
from dispatchsupport.codex import git, init_repo


def _fingerprint(workdir: Path) -> str:
    result = CliRunner().invoke(cli, ["codex", "fingerprint", "--cd", str(workdir), "--format", "json"])
    assert result.exit_code == 0, result.output
    document = json.loads(result.output)
    assert document["workspace"] == str(workdir.resolve())
    return document["fingerprint"]


def _git_state(repo: Path) -> tuple[set[str], bytes]:
    objects = {str(path.relative_to(repo)) for path in (repo / ".git/objects").rglob("*") if path.is_file()}
    index = repo / ".git/index"
    return objects, index.read_bytes() if index.exists() else b""


def test_the_digest_follows_head_the_index_and_the_working_tree(tmp_path: Path) -> None:
    repo = init_repo(tmp_path / "repo")
    (repo / ".gitignore").write_text("ignored.tmp\n", encoding="utf-8")
    git(repo, "add", ".gitignore")
    git(repo, "commit", "-q", "-m", "ignore")
    clean = _fingerprint(repo)
    assert clean.startswith("sha256:") and len(clean) == len("sha256:") + 16
    assert _fingerprint(repo) == clean

    (repo / "ignored.tmp").write_text("noise\n", encoding="utf-8")
    assert _fingerprint(repo) == clean

    (repo / "new.txt").write_text("hello\n", encoding="utf-8")
    untracked = _fingerprint(repo)
    (repo / "new.txt").write_text("hello2\n", encoding="utf-8")
    untracked2 = _fingerprint(repo)
    git(repo, "add", "new.txt")
    staged = _fingerprint(repo)
    (repo / "README.md").write_text("changed\n", encoding="utf-8")
    unstaged = _fingerprint(repo)
    git(repo, "commit", "-q", "-am", "more")
    new_head = _fingerprint(repo)  # a clean tree again, at another HEAD
    assert len({clean, untracked, untracked2, staged, unstaged, new_head}) == 6


def test_an_unborn_repository_yields_a_digest_with_an_empty_head(tmp_path: Path) -> None:
    repo = init_repo(tmp_path / "unborn", commit=False)
    first = _fingerprint(repo)
    assert first.startswith("sha256:")
    (repo / "file.txt").write_text("x\n", encoding="utf-8")
    assert _fingerprint(repo) != first


def test_a_directory_outside_git_prints_not_git(tmp_path: Path) -> None:
    plain = tmp_path / "plain"
    plain.mkdir()
    result = CliRunner().invoke(cli, ["codex", "fingerprint", "--cd", str(plain)])
    assert result.exit_code == 0, result.output
    assert result.output == f"[CODEX_FINGERPRINT: {NOT_GIT} workspace={plain.resolve()}]\n"


def test_no_fingerprint_writes_a_git_object_or_the_index(tmp_path: Path) -> None:
    repo = init_repo(tmp_path / "repo")
    (repo / "staged.txt").write_text("staged\n", encoding="utf-8")
    git(repo, "add", "staged.txt")
    (repo / "untracked.txt").write_text("u\n", encoding="utf-8")
    (repo / "README.md").write_text("modified\n", encoding="utf-8")
    # A tracked file whose stat changed but content did not: a plain `git status` would rewrite the index.
    stamp = (repo / "staged.txt").stat().st_mtime + 10
    os.utime(repo / "staged.txt", (stamp, stamp))
    before = _git_state(repo)
    workspace_fingerprint(repo)
    _fingerprint(repo)
    assert _git_state(repo) == before
    assert not (repo / ".git/index.lock").exists()


def test_a_failed_git_read_prints_no_digest(tmp_path: Path) -> None:
    repo = init_repo(tmp_path / "repo")
    (repo / ".git/index").write_bytes(b"this is not an index")
    with pytest.raises(CodexGitFailedError):
        workspace_fingerprint(repo)
    for args in ([], ["--format", "json"]):
        result = CliRunner().invoke(cli, ["codex", "fingerprint", "--cd", str(repo), *args])
        assert result.exit_code == 2
        assert "sha256:" not in result.output
        assert "CODEX_GIT_FAILED" in result.output
    assert json.loads(result.output)["error"]["code"] == "CODEX_GIT_FAILED"


def test_an_inherited_git_dir_does_not_redirect_the_fingerprint(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    repo = init_repo(tmp_path / "repo")
    other = init_repo(tmp_path / "other")
    (other / "extra.txt").write_text("x\n", encoding="utf-8")
    expected = workspace_fingerprint(repo)
    monkeypatch.setenv("GIT_DIR", str(other / ".git"))
    monkeypatch.setenv("GIT_INDEX_FILE", str(other / ".git/index"))
    assert workspace_fingerprint(repo) == expected


def test_a_missing_directory_is_an_argument_error(tmp_path: Path) -> None:
    result = CliRunner().invoke(cli, ["codex", "fingerprint", "--cd", str(tmp_path / "missing"), "--format", "json"])
    assert result.exit_code == 2
    assert json.loads(result.output)["error"]["code"] == "ARGUMENT_INVALID"
