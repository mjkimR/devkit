"""Boundary Git facts derived from core's worktree records, status paths and file digests."""

import hashlib
import os
from pathlib import Path

import pytest
from devkit_core.core import WorktreeRecord

from devkit_adaptive.base.errors import WorktreeUnavailable
from devkit_adaptive.features.boundary.repositories import git


def test_dirty_strips_directory_slashes_and_merges_names(monkeypatch):
    # dirty_paths already lists both names of a rename, sorted; a directory keeps Git's trailing slash there.
    monkeypatch.setattr(git, "dirty_paths", lambda root: ["nested", "nested/", "new name", "old name"])
    assert git.dirty(Path("/repo")) == ["nested", "new name", "old name"]


@pytest.mark.parametrize(
    "record,available",
    [
        ({}, True),
        ({"locked": ""}, True),
        ({"prunable": ""}, False),
        ({"prunable": "moved"}, False),
        ({"bare": True}, False),
    ],
)
def test_require_worktree_refuses_bare_and_prunable_records(monkeypatch, tmp_path, record, available):
    monkeypatch.setattr(git, "worktree_records", lambda root: [WorktreeRecord(path=tmp_path, **record)])
    if available:
        assert git.require_worktree(tmp_path, tmp_path) == tmp_path.resolve()
    else:
        with pytest.raises(WorktreeUnavailable):
            git.require_worktree(tmp_path, tmp_path)


def test_require_worktree_refuses_an_unlisted_path(monkeypatch, tmp_path):
    monkeypatch.setattr(git, "worktree_records", lambda root: [])
    with pytest.raises(WorktreeUnavailable):
        git.require_worktree(tmp_path, tmp_path)


def test_digest_of_files_links_and_missing_paths(tmp_path):
    (tmp_path / "file").write_bytes(b"content")
    os.symlink("file", tmp_path / "link")
    (tmp_path / "dir").mkdir()
    assert git.digest(tmp_path, "file") == hashlib.sha256(b"content").hexdigest()
    assert git.digest(tmp_path, "link") == hashlib.sha256(b"file").hexdigest()
    assert git.digest(tmp_path, "dir") is None
    assert git.digest(tmp_path, "missing") is None
