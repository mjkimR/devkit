"""Storage boundaries for private notes. Binding and schema validation belong to the use case."""

from __future__ import annotations

import json
import os
import re
import stat
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier

import pytest
from coresupport.git import git
from devkit_core.base.errors import LockHeldError, UnsafePathError
from devkit_core.core.locks import file_lock
from devkit_dist.features.project.models.working_context import ContextStaleError, ContextUnverifiedError
from devkit_dist.features.project.repositories.working_context import ContextStore, ContextUnavailableError
from devkit_dist.features.project.usecases.working_context import WorkingContext


def _slot(repo: Path, assignment: str = "writer") -> ContextStore:
    return ContextStore(repo, str(repo / ".git"), "task", assignment)


@pytest.fixture
def saved(repo: Path) -> tuple[ContextStore, Path]:
    slot = _slot(repo)
    with slot.locked(create=True):
        slot.write({"revision": 0})
    (note,) = (repo / ".git" / "devkit-context").glob("*.json")
    return slot, note


def test_reads_and_stale_updates_never_create_storage(repo: Path) -> None:
    slot = _slot(repo)
    assert slot.read() is None
    with pytest.raises(ContextStaleError), slot.locked():
        pytest.fail("locked an absent note")
    with pytest.raises(ContextUnavailableError):
        slot.write({})
    assert not (repo / ".git" / "devkit-context").exists()


def test_private_paths_and_lock_free_refresh(repo: Path) -> None:
    slot = _slot(repo, "../../untrusted/\nname")
    directory = repo / ".git" / "devkit-context"
    with slot.locked(create=True):
        slot.write({"next_action": "read the file"})
    (note,) = directory.glob("*.json")
    lock = note.with_suffix(".lock")
    assert re.fullmatch(r"[a-f0-9]{64}\.json", note.name)
    assert set(directory.iterdir()) == {note, lock}
    assert stat.S_IMODE(directory.stat().st_mode) == 0o700
    assert all(stat.S_IMODE(path.stat().st_mode) == 0o600 for path in (note, lock))
    lock.unlink()
    assert slot.read() == {"next_action": "read the file"}
    assert not lock.exists()
    for create in (False, True):
        with pytest.raises(ContextUnavailableError), slot.locked(create=create):
            pytest.fail("recreated a missing lock for an existing note")
    assert not lock.exists()


@pytest.mark.contract("CAP-DIST-working-context#local-data")
def test_separate_git_directory_inside_checkout_cannot_hold_notes(tmp_path: Path) -> None:
    root = tmp_path.resolve() / "main"
    root.mkdir()
    common = root / "admin"
    git(root, "init", "-q", "--separate-git-dir", str(common))
    assert git(root, "rev-parse", "--path-format=absolute", "--git-common-dir").strip() == str(common)
    assert "admin/HEAD" in git(root, "ls-files", "--others", "--exclude-standard").splitlines()
    git(root, "config", "user.name", "Test")
    git(root, "config", "user.email", "test@example.invalid")
    git(root, "-c", "commit.gpgsign=false", "commit", "--allow-empty", "-qm", "base")
    linked = root.parent / "linked"
    git(root, "worktree", "add", "--detach", str(linked))
    for checkout in (root, linked):
        with pytest.raises(UnsafePathError):
            ContextStore(checkout, str(common), "task", "writer")
    assert not (common / "devkit-context").exists()


def test_git_identity_uses_the_checkout_not_inherited_overrides(repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    other = repo.parent / "other" / repo.name
    other.mkdir(parents=True)
    git(other, "init", "-q")
    monkeypatch.setenv("GIT_DIR", str(other / ".git"))
    monkeypatch.setenv("GIT_WORK_TREE", str(repo))
    with pytest.raises(ContextUnverifiedError):
        ContextStore(repo, str(other / ".git"), "task", "writer")
    child = repo / "child"
    child.mkdir()
    with pytest.raises(ContextUnverifiedError):
        ContextStore(child, str(repo / ".git"), "task", "writer")
    assert _slot(repo).read() is None
    assert not (other / ".git" / "devkit-context").exists()


@pytest.mark.parametrize("kind", ["note", "lock", "directory"])
def test_rejects_nonprivate_modes(saved: tuple[ContextStore, Path], kind: str) -> None:
    slot, note = saved
    path = {"note": note, "lock": note.with_suffix(".lock"), "directory": note.parent}[kind]
    path.chmod(0o755 if path.is_dir() else 0o640)
    original = note.read_bytes()
    with pytest.raises(ContextUnavailableError):
        slot.read()
    with pytest.raises(ContextUnavailableError), slot.locked(create=True):
        pytest.fail("accepted unsafe permissions")
    assert note.read_bytes() == original


@pytest.mark.parametrize("kind", ["note", "lock", "directory"])
def test_rejects_symlinks(saved: tuple[ContextStore, Path], kind: str) -> None:
    slot, note = saved
    path = {"note": note, "lock": note.with_suffix(".lock"), "directory": note.parent}[kind]
    target = path.rename(path.with_name("foreign"))
    path.symlink_to(target)
    before = note.read_bytes()
    with pytest.raises(UnsafePathError):
        slot.read()
    with pytest.raises(UnsafePathError), slot.locked(create=True):
        pytest.fail("followed a symlink")
    assert path.is_symlink() and note.read_bytes() == before


@pytest.mark.parametrize("suffix", [".json", ".lock"])
def test_rejects_hard_links(saved: tuple[ContextStore, Path], suffix: str) -> None:
    slot, note = saved
    alias = note.parent / "foreign"
    alias.hardlink_to(note.with_suffix(suffix))
    before = alias.read_bytes()
    with pytest.raises(UnsafePathError):
        slot.read()
    with pytest.raises(UnsafePathError), slot.locked():
        pytest.fail("accepted a hard link")
    assert alias.read_bytes() == before


@pytest.mark.parametrize("raw", [b"\xff", b"[1]", b'{"private":', b'{"private":0,"private":1}', b'{"private":NaN}'])
def test_corruption_is_not_absence_or_disclosed(saved: tuple[ContextStore, Path], raw: bytes) -> None:
    slot, note = saved
    note.write_bytes(raw)
    with pytest.raises(ContextUnavailableError) as error:
        slot.read()
    assert "private" not in str(error.value)
    assert note.read_bytes() == raw


def test_interrupted_replace_keeps_complete_old_record_and_releases_lock(
    saved: tuple[ContextStore, Path], monkeypatch: pytest.MonkeyPatch
) -> None:
    slot, note = saved

    def interrupt(source: Path, destination: Path) -> None:
        assert destination == note
        assert stat.S_IMODE(source.stat().st_mode) == 0o600
        assert slot.read() == {"revision": 0}
        raise OSError("private fault detail")

    with monkeypatch.context() as patch:
        patch.setattr(os, "replace", interrupt)
        with pytest.raises(ContextUnavailableError) as error, slot.locked():
            slot.write({"revision": 1})
    assert "private fault detail" not in str(error.value)
    assert set(note.parent.iterdir()) == {note, note.with_suffix(".lock")}
    with slot.locked():
        assert slot.read() == {"revision": 0}
        slot.write({"revision": 1})
    assert slot.read() == {"revision": 1}


def test_racing_checkouts_serialize_only_the_same_slot(repo: Path, saved: tuple[ContextStore, Path]) -> None:
    first, note = saved
    git(repo, "commit", "-q", "--allow-empty", "-m", "initial")
    linked = repo.parent / "linked"
    git(repo, "worktree", "add", "-q", "--detach", str(linked))
    second = ContextStore(linked, str(repo / ".git"), "task", "writer")
    other = ContextStore(linked, str(repo / ".git"), "task", "review")
    with first.locked(), other.locked(create=True):
        other.write({"revision": 3})
        with pytest.raises(LockHeldError), file_lock(note.with_suffix(".lock"), timeout=0):
            pytest.fail("slot lock is not held")
        assert second.read() == {"revision": 0}

    start = Barrier(2, timeout=5)

    def checkpoint(slot: ContextStore) -> bool:
        observed = slot.read()
        start.wait()
        with slot.locked():
            if slot.read() != observed:
                return False
            slot.write({"revision": 1})
            return True

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(checkpoint, (first, second))) == [False, True]
    assert first.read() == second.read() == {"revision": 1}
    with first.locked():
        first.remove()
    assert second.read() is None
    with pytest.raises(ContextStaleError), second.locked():
        pytest.fail("resurrected a retired assignment")
    assert _slot(repo, "review").read() == {"revision": 3}


@pytest.mark.parametrize("role", ["host", "writer"])
def test_competing_bindings_share_one_membership_check(repo: Path, monkeypatch, role):
    monkeypatch.setenv("CODEX_THREAD_ID", "lead")
    task = {"task_id": "build", "origin": "default", "approach": "sdd"}
    barrier = Barrier(2)

    def bind(key):
        payload = dict(
            task_context={"mode": "continue", "task_id": "build", "state": "active", "evidence": [task]},
            project=str(repo / ".git"),
            worktree=str(repo),
            request="request",
            assignment=key,
            role=role,
            scope="test",
            host="lead",
            authorized=True,
            caller="lead" if role == "host" else "child",
            name="search",
            completion="done",
            brief="read",
        )
        barrier.wait(timeout=10)
        try:
            WorkingContext().execute(repo, "bind", json.dumps(payload).encode())
            return True
        except ContextUnverifiedError:
            return False

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(bind, ["one", "two"])) == [False, True]
    assert len(list((repo / ".git/devkit-context").glob("*.json"))) == 1
