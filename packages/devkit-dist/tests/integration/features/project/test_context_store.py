"""Storage boundaries for private notes. Binding and schema validation belong to the use case."""

from __future__ import annotations

import hashlib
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
from devkit_core.core.locks import file_lock, flock_fd
from devkit_dist.features.project.models.working_context import ContextStaleError, ContextUnverifiedError
from devkit_dist.features.project.repositories.working_context import ContextStore, ContextUnavailableError
from devkit_dist.features.project.usecases.working_context import WorkingContext


def _slot(repo: Path, assignment: str = "writer") -> ContextStore:
    return ContextStore(repo, "task", assignment)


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
    with pytest.raises(ContextUnverifiedError), slot.membership(shared=True):
        pytest.fail("entered discovery without a membership lock")
    with pytest.raises(ContextStaleError), slot.locked():
        pytest.fail("locked an absent note")
    with pytest.raises(ContextUnavailableError):
        slot.write({})
    assert not (repo / ".git" / "devkit-context").exists()


def _assignment() -> dict[str, object]:
    task = {"task_id": "build", "origin": "default", "approach": "sdd"}
    return dict(
        task_context={"mode": "continue", "task_id": "build", "state": "active", "evidence": [task]},
        confirmed=True,
        request="request",
        assignment="writer",
    )


def test_existing_membership_read_excludes_binding_changes(saved: tuple[ContextStore, Path]) -> None:
    slot, note = saved
    fd = os.open(note.parent, os.O_RDONLY | os.O_DIRECTORY)
    try:
        with slot.membership(shared=True), pytest.raises(LockHeldError):
            flock_fd(fd, target=note.parent, timeout=0)
        flock_fd(fd, target=note.parent, timeout=0)
    finally:
        os.close(fd)


@pytest.mark.parametrize("confirm", [False, True])
def test_first_refresh_cannot_miss_a_sharing_hold(repo: Path, monkeypatch: pytest.MonkeyPatch, confirm: bool) -> None:
    context = WorkingContext()
    directory = repo / ".git" / "devkit-context"
    proof = _assignment()
    raw = json.dumps(proof).encode() if confirm else b""
    monkeypatch.setenv("CODEX_THREAD_ID", "lead")

    def bind_and_hold() -> None:
        binding = dict(proof, name="search", completion="done", brief="private")
        receipt = context.execute(repo, "bind", json.dumps(binding).encode())
        report = dict(proof, **receipt, shared=True)
        assert context.execute(repo, "bind", json.dumps(report).encode()) == {"shared": True}

    held = ContextStore.held

    def interleave(store: ContextStore, caller: str) -> bool:
        blocked = held(store, caller)
        # An unlocked reader could observe no hold, then return the new private note.
        if not directory.exists():
            bind_and_hold()
        return blocked

    monkeypatch.setattr(ContextStore, "held", interleave)
    with pytest.raises(ContextUnverifiedError):
        context.execute(repo, "refresh", raw, confirm=confirm)
    assert not directory.exists()
    bind_and_hold()
    with pytest.raises(ContextUnverifiedError):
        context.execute(repo, "refresh", raw, confirm=confirm)


@pytest.mark.parametrize("damage", ["json", "key", "schema"])
def test_unrelated_corruption_reports_only_an_opaque_identifier(
    repo: Path, monkeypatch: pytest.MonkeyPatch, damage: str
) -> None:
    monkeypatch.setenv("CODEX_THREAD_ID", "lead")
    context = WorkingContext()
    binding = dict(_assignment(), name="search", completion="done", brief="confidential")
    context.execute(repo, "bind", json.dumps(binding).encode())
    directory = repo / ".git" / "devkit-context"
    (first,) = directory.glob("*.json")
    monkeypatch.setenv("CODEX_THREAD_ID", "sibling")
    sibling = dict(binding, assignment="other", name="other")
    receipt = context.execute(repo, "bind", json.dumps(sibling).encode())
    report = dict(_assignment(), **receipt, shared=True)
    context.execute(repo, "bind", json.dumps(report).encode())
    (bad,) = set(directory.glob("*.json")) - {first}
    if damage == "schema":
        bad.write_text(json.dumps(dict(json.loads(bad.read_text()), version=77)))
    else:
        bad = bad.rename(directory / "untrusted\nname.json")
        if damage == "json":
            bad.write_text('{"confidential":')
    before = {path: path.read_bytes() for path in directory.iterdir()}
    token = hashlib.sha256(os.fsencode(bad.name)).hexdigest()[:16]
    monkeypatch.setenv("CODEX_THREAD_ID", "lead")
    with pytest.raises(ContextUnavailableError) as error:
        context.execute(repo, "refresh", b"")
    message = str(error.value)
    assert f"record id {token}" in message
    assert "confidential" not in message and "untrusted" not in message and "sibling" not in message
    assert {path: path.read_bytes() for path in directory.iterdir()} == before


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
            _slot(checkout)
    assert not (common / "devkit-context").exists()


def test_git_identity_uses_the_checkout_not_inherited_overrides(repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    other = repo.parent / "other" / repo.name
    other.mkdir(parents=True)
    git(other, "init", "-q")
    monkeypatch.setenv("GIT_DIR", str(other / ".git"))
    monkeypatch.setenv("GIT_WORK_TREE", str(repo))
    assert _slot(repo).project == str(repo / ".git")
    child = repo / "child"
    child.mkdir()
    with pytest.raises(ContextUnverifiedError):
        _slot(child)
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


def test_read_sanitizes_validator_failure(saved: tuple[ContextStore, Path]) -> None:
    slot, note = saved

    def reject(record: dict[str, object]) -> None:
        raise ContextUnavailableError(f"Unexpected entry: {record}")

    with pytest.raises(ContextUnavailableError) as error:
        slot.read(validate=reject)
    token = hashlib.sha256(os.fsencode(note.name)).hexdigest()[:16]
    assert f"record id {token}" in str(error.value)
    assert "revision" not in str(error.value)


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
    second = ContextStore(linked, "task", "writer")
    other = ContextStore(linked, "task", "review")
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


def test_competing_bindings_share_one_membership_check(repo: Path, monkeypatch):
    monkeypatch.setenv("CODEX_THREAD_ID", "lead")
    barrier = Barrier(2)

    def bind(key):
        payload = dict(
            _assignment(),
            assignment=key,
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


@pytest.mark.parametrize("role", ["writer", "reader"])
def test_old_delegate_file_stays_private_and_occupied(repo: Path, monkeypatch: pytest.MonkeyPatch, role: str) -> None:
    context = WorkingContext()
    monkeypatch.setenv("CODEX_THREAD_ID", "lead")
    proof = _assignment()
    binding = dict(proof, name="search", completion="done", brief="private")
    receipt = context.execute(repo, "bind", json.dumps(binding).encode())
    (note,) = (repo / ".git/devkit-context").glob("*.json")
    old = dict(json.loads(note.read_text()), role=role, host="original", scope="src/")
    old["correction"] = dict(instruction="private", rationale="why", completion="done", next_action="inspect")
    note.write_text(json.dumps(old))
    before = note.read_bytes()
    current = dict(proof, **receipt)
    for operation, payload, options in [
        ("refresh", {}, {}),
        ("refresh", proof, {"confirm": True}),
        ("bind", binding, {}),
        ("bind", dict(current, shared=True), {}),
        ("retire", dict(proof, stopped=True), {"preview": True}),
        ("retire", dict(current, stopped=True), {}),
        ("checkpoint", dict(current, changes={"progress": "new"}), {}),
    ]:
        with pytest.raises(ContextUnverifiedError) as error:
            context.execute(repo, operation, json.dumps(payload).encode(), **options)
        assert "private" not in str(error.value)
    independent = dict(binding, assignment="next", request="new", brief="new")
    context.execute(repo, "bind", json.dumps(independent).encode())
    assert context.execute(repo, "refresh", b"")["brief"] == "new"
    assert note.read_bytes() == before


def test_hold_blocks_updates_until_last_owned_note_retires(repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CODEX_THREAD_ID", "lead")
    context = WorkingContext()
    proof = _assignment()
    binding = dict(proof, name="search", completion="done", brief="private")
    first = context.execute(repo, "bind", json.dumps(binding).encode())
    second = context.execute(repo, "bind", json.dumps(dict(binding, assignment="b", name="b")).encode())
    report = dict(proof, **first, shared=True)
    assert context.execute(repo, "bind", json.dumps(report).encode()) == {"shared": True}
    third = dict(binding, assignment="c", name="c")
    for receipt in (first, second):
        with pytest.raises(ContextUnverifiedError):
            context.execute(repo, "bind", json.dumps(third).encode())
        checkpoint = dict(proof, **receipt, changes={"progress": "new"})
        with pytest.raises(ContextUnverifiedError):
            context.execute(repo, "checkpoint", json.dumps(checkpoint).encode())
        stop = dict(proof, assignment=receipt["assignment"], stopped=True)
        version = context.execute(repo, "retire", json.dumps(stop).encode(), preview=True)
        assert version["revision"] == 0
        assert context.execute(repo, "retire", json.dumps(dict(stop, **version)).encode()) == {"retired": True}
    assert context.execute(repo, "bind", json.dumps(third).encode())["revision"] == 0
