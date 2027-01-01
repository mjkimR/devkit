"""Real processes and Git checkouts, with simulated threads sharing one session."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
from coresupport.git import git
from coresupport.git import isolated_git as isolated_git
from coresupport.git import repo as repo
from devkit_core.core.git import dirty_paths, ignored_paths

HOST = "host-thread"
TASK = {"task_id": "patch", "approach": "sdd", "origin": "default"}
ACTIVE = {"mode": "continue", "task_id": "patch", "state": "active", "evidence": [TASK]}
UNVERIFIED = "CONTEXT_UNVERIFIED"
STALE = "CONTEXT_STALE"
REFRESH = "context refresh --confirm"
SAVE = "context checkpoint"


@pytest.fixture(autouse=True)
def _shell(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    for key in list(os.environ):
        if key.startswith(("CODEX_", "DEVKIT_")):
            monkeypatch.delenv(key)
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("CODEX_SESSION_ID", "shared-session")


def _invoke(
    root: Path, thread: str | None, command: str, payload=None, *, text=False, stdout=subprocess.PIPE
) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    if thread:
        env["CODEX_THREAD_ID"] = thread
    args = [sys.executable, "-m", "devkit_dist", *command.split()]
    if not command.startswith("get-context"):
        args.extend(("--format", "text" if text else "json"))
    return subprocess.run(
        args,
        cwd=root,
        env=env,
        input=json.dumps(payload) if payload is not None else "",
        stdout=stdout,
        stderr=subprocess.PIPE,
        encoding="utf-8",
        timeout=30,
    )


def _ok(result):
    assert (result.returncode, result.stderr) == (0, ""), result
    return json.loads(result.stdout)


def _denied(result, code=UNVERIFIED):
    assert result.returncode == 2, result
    assert "private-" not in result.stdout + result.stderr
    if result.stderr:
        assert result.stdout == "" and f"({code})" in result.stderr and "[ACTION]" in result.stderr
    else:
        error = json.loads(result.stdout)["error"]
        assert error["code"] == code and error["advisory"]["action"]


def _proof(assignment="host"):
    return {"task_context": ACTIVE, "request": "private-request", "assignment": assignment, "confirmed": True}


def _bind(root, proof, *, thread=HOST, **brief):
    binding = proof | {
        "name": f"private-{proof['assignment']}-name",
        "completion": "private-check-passes",
        "brief": f"private-{proof['assignment']}-brief",
    }
    receipt = _ok(_invoke(root, thread, "context bind", binding | brief))
    assert receipt.pop("assignment") == proof["assignment"] and receipt["revision"] == 0
    return receipt


@pytest.fixture
def linked(repo: Path) -> Path:
    git(repo, "commit", "--allow-empty", "-qm", "base")
    root = repo.parent / "linked"
    git(repo, "worktree", "add", "--detach", str(root))
    return root


def test_bare_refresh_refuses_without_waiting_for_stdin(tmp_path):
    with subprocess.Popen(
        [sys.executable, "-m", "devkit_dist", "context", "refresh"],
        cwd=tmp_path,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    ) as process:
        try:
            assert process.wait(timeout=10) == 2
        finally:
            process.kill()
        stdout, stderr = process.communicate()
        assert stdout == b"" and b"(CONTEXT_UNVERIFIED)" in stderr
    assert not list(tmp_path.iterdir())


@pytest.mark.contract("CAP-DIST-working-context#concurrent-saves")
def test_confirmed_views_isolate_concurrent_revisions(repo: Path, linked: Path) -> None:
    host = _proof()
    second = _proof("second")
    other = _proof("other")
    initial = _bind(repo, host)
    draft = _bind(linked, second)
    _bind(repo, other, thread="other-thread")
    assert len(list((repo / ".git/devkit-context").glob("*.json"))) == 3

    old = host | initial | {"changes": {"next_action": "stage the edit"}}
    version = _ok(_invoke(repo, HOST, SAVE, old))
    correction = {
        "instruction": "leave the index alone",
        "rationale": "private-host-decision",
        "next_action": "inspect the unstaged diff",
        "outstanding": "private-host-waiting-for-review",
        "pending": "private-host-open-question",
    }
    evidence = ["https://example.invalid/private-second-evidence"]
    progress = {"next_action": "private-second-run-tests", "evidence": evidence}
    with ThreadPoolExecutor(max_workers=3) as pool:
        first = pool.submit(_invoke, repo, HOST, SAVE, host | version | {"changes": correction})
        update = pool.submit(_invoke, linked, HOST, SAVE, second | draft | {"changes": progress})
        read = pool.submit(_invoke, repo, "other-thread", REFRESH, other)
    assert _ok(first.result()) == version | {"revision": 2}
    current = _ok(update.result())
    assert current == draft | {"revision": 1}
    view = _ok(read.result())
    assert view["brief"] == "private-other-brief"
    assert "private-host" not in read.result().stdout and "private-second" not in read.result().stdout
    _denied(_invoke(repo, "other-thread", SAVE, host | version | {"revision": 2, "changes": progress}))
    _denied(_invoke(linked, HOST, REFRESH, host))
    _denied(_invoke(repo, HOST, REFRESH, second))
    _denied(_invoke(repo, HOST, SAVE, second | current | {"changes": progress}))

    recovered = _ok(_invoke(repo, HOST, REFRESH, host))
    assert correction.items() <= recovered.items()
    assert "stage the edit" not in str(recovered) and "private-second" not in str(recovered)
    own = _ok(_invoke(linked, HOST, REFRESH, second))
    assert own["next_action"] == progress["next_action"] and "evidence" not in own
    assert "private-host" not in str(own) and "private-other" not in str(own)
    assert _ok(_invoke(linked, HOST, REFRESH + " --evidence", second))["evidence"] == evidence
    folder = repo / ".git/devkit-context"
    snapshot = {path: path.read_bytes() for path in folder.iterdir()}
    for root, thread, detail in ((repo, HOST, recovered), (repo, "other-thread", view), (linked, HOST, own)):
        native = _ok(_invoke(root, thread, "context refresh"))
        assert "Verify" in native["reminder"] and native == detail
        assert TASK.items() <= native.items() and native["request"] == host["request"]
        assert not {"progress", "evidence", "tags"} & native.keys()
        with subprocess.Popen(
            [sys.executable, "-m", "devkit_dist", "context", "refresh"],
            cwd=root,
            env=os.environ | {"CODEX_THREAD_ID": thread},
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        ) as process:
            assert process.wait(timeout=10) == 0
            stdout, stderr = process.communicate()
            assert not stderr and (detail.get("next_action") or detail["brief"]).encode() in stdout
            assert b"stage the edit" not in stdout
    assert snapshot == {path: path.read_bytes() for path in folder.iterdir()}

    edits = [second | current | {"changes": {"progress": f"private-version-{i}"}} for i in range(2)]
    with ThreadPoolExecutor(max_workers=2) as pool:
        attempts = [pool.submit(_invoke, linked, HOST, SAVE, edit) for edit in edits]
    results = [attempt.result() for attempt in attempts]
    assert sorted(result.returncode for result in results) == [0, 2]
    winner = next(i for i, result in enumerate(results) if result.returncode == 0)
    assert _ok(results[winner]) == current | {"revision": 2}
    _denied(results[1 - winner], STALE)
    latest = _ok(_invoke(linked, HOST, REFRESH + " --detail", second))
    assert latest["progress"] == f"private-version-{winner}" and latest["revision"] == 2
    assert dirty_paths(repo) == dirty_paths(linked) == []


def test_ambiguous_shell_and_broken_storage_never_disclose_a_candidate(repo: Path, linked: Path) -> None:
    proof = _proof()
    initial = _bind(linked, proof)
    (record,) = (repo / ".git/devkit-context").glob("*.json")
    saved = record.read_bytes()
    _denied(_invoke(linked, None, "context refresh", proof, text=True))
    _denied(_invoke(linked, None, REFRESH, proof))
    _denied(_invoke(linked, "other-thread", REFRESH, proof))
    _denied(_invoke(repo, HOST, REFRESH, proof))
    _denied(_invoke(linked, HOST, REFRESH, proof | {"confirmed": False}))
    conflict = ACTIVE | {"evidence": [TASK, TASK | {"origin": "/spec"}]}
    _denied(_invoke(linked, HOST, REFRESH, proof | {"task_context": conflict}), "TASK_APPROACH_UNRESOLVED")
    assert record.read_bytes() == saved
    target = record.with_suffix(".saved")
    record.rename(target)
    record.symlink_to(target)
    changes = {"changes": {"progress": "private-resumed"}}
    _denied(_invoke(linked, HOST, SAVE, proof | initial | changes), "PATH_UNSAFE")
    assert record.is_symlink() and target.read_bytes() == saved
    record.unlink()
    target.rename(record)
    view = _ok(_invoke(linked, HOST, REFRESH, proof))
    assert view["brief"] == "private-host-brief"
    refreshed = {key: view[key] for key in ("generation", "revision")}
    assert _ok(_invoke(linked, HOST, SAVE, proof | refreshed | changes)) == initial | {"revision": 1}

    record.write_bytes(b'{"private-malformed":')
    for text in (False, True):
        _denied(_invoke(linked, HOST, REFRESH, proof, text=text), "CONTEXT_UNAVAILABLE")
    assert record.read_bytes() == b'{"private-malformed":'


@pytest.mark.contract("CAP-DIST-working-context#conditional-mutation")
def test_lost_receipt_and_interrupted_work_require_new_preview(linked: Path) -> None:
    proof = _proof()
    initial = _bind(linked, proof)
    pending = {"pending": "private-verify-publication-before-retry"}
    # Lose the acknowledgement after saving. The caller must reconcile before retrying.
    read_fd, write_fd = os.pipe()
    os.close(read_fd)
    try:
        lost = _invoke(linked, HOST, SAVE, proof | initial | {"changes": pending}, stdout=write_fd)
    finally:
        os.close(write_fd)
    assert (lost.returncode, lost.stderr) == (2, "")
    (linked / "patch").write_text("unsaved in note")
    (linked / "foreign").write_text("another assignment")

    owner = proof | {"stopped": True}
    preview = "context retire --preview"
    _denied(_invoke(linked, HOST, preview, owner | {"stopped": False}))
    _denied(_invoke(linked, "returning-host", preview, owner))
    observed = _ok(_invoke(linked, HOST, preview, owner))
    assert observed == initial | {"revision": 1}
    assert dirty_paths(linked) == ["foreign", "patch"]
    assert (linked / "patch").read_text() == "unsaved in note"
    assert git(linked, "diff", "--cached") == ""

    # Model a delayed checkpoint arriving between observation and apply.
    delayed = proof | observed | {"changes": {"progress": "private-late-edit"}}
    updated = _ok(_invoke(linked, HOST, SAVE, delayed))
    assert updated == initial | {"revision": 2}
    _denied(_invoke(linked, HOST, "context retire", owner | observed), STALE)
    latest = _ok(_invoke(linked, HOST, REFRESH + " --detail", proof))
    assert latest["progress"] == "private-late-edit" and latest["pending"] == pending["pending"]
    fresh = _ok(_invoke(linked, HOST, preview, owner))
    assert fresh == updated
    assert _ok(_invoke(linked, HOST, "context retire", owner | fresh)) == {"retired": True}
    _denied(_invoke(linked, HOST, REFRESH, proof))
    _denied(_invoke(linked, HOST, SAVE, delayed | fresh), STALE)
    rebound = _bind(linked, proof)
    assert rebound["generation"] != initial["generation"]
    _denied(_invoke(linked, HOST, SAVE, delayed | initial), STALE)
    assert "pending" not in _ok(_invoke(linked, HOST, REFRESH, proof))
    assert (linked / "foreign").read_text() == "another assignment"
    assert (linked / "patch").read_text() == "unsaved in note"


@pytest.mark.parametrize("approach,changed", [("sdd", "adaptive-dev"), ("adaptive-dev", "sdd")])
def test_guidance_and_note_loss_keep_the_original_task(repo: Path, approach: str, changed: str) -> None:
    config = repo / ".devkit/config.toml"
    config.parent.mkdir()
    config.write_text(f'[development]\napproach = "{approach}"\n')
    _ok(_invoke(repo, HOST, "sync --no-agents"))
    command = "config task-approach"
    task = _ok(_invoke(repo, HOST, command, {"mode": "new", "task_id": "patch"}))["task"]
    assert task == {"task_id": "patch", "approach": approach, "origin": ".devkit/config.toml"}
    continuation = ACTIVE | {"evidence": [task]}
    before = dirty_paths(repo)
    guidance = _ok(_invoke(repo, HOST, "get-context devkit"))
    assert _ok(_invoke(repo, HOST, "get-context devkit")) == guidance
    assert dirty_paths(repo) == before and not (repo / ".git/devkit-context").exists()

    proof = _proof() | {"task_context": continuation}
    _bind(repo, proof)
    config.write_text(f'[development]\napproach = "{changed}"\n')
    reminder = _ok(_invoke(repo, HOST, "context refresh"))
    assert reminder["request"] == proof["request"] and reminder["brief"] == "private-host-brief"
    checkpoint = {key: reminder[key] for key in ("generation", "revision")}
    checkpoint.update(request=proof["request"], assignment="host", confirmed=True, changes={"progress": "checked"})
    _denied(_invoke(repo, HOST, SAVE, checkpoint))
    # Recheck the original task independently of the reminder and the new default.
    assert _ok(_invoke(repo, HOST, command, continuation))["task"] == task
    assert _ok(_invoke(repo, HOST, SAVE, checkpoint | {"task_context": continuation}))["revision"] == 1
    assert _ok(_invoke(repo, HOST, REFRESH + " --detail", proof))["progress"] == "checked"
    (record,) = (repo / ".git/devkit-context").glob("*.json")
    record.unlink()
    _denied(_invoke(repo, HOST, REFRESH, proof))
    resumed = _ok(_invoke(repo, HOST, command, continuation))
    assert resumed["task"] == task and resumed["project"]["approach"] == changed
    assert dirty_paths(repo) == before and not record.exists()


def test_fresh_clone_recovers_only_durable_facts(repo: Path) -> None:
    git(repo, "commit", "--allow-empty", "-qm", "source")
    source = git(repo, "rev-parse", "HEAD").strip()
    task = TASK | {"approach": "adaptive-dev", "origin": "/adaptive-dev"}
    handoff = repo / ".devkit/adaptive-dev.md"
    handoff.parent.mkdir()
    handoff.write_text(
        f"# Current context\nSource: {source}\n"
        "## Goal and intended usage\nVerify the patch.\n"
        "## Retained decisions and current choices\nKeep the index unchanged.\n"
        "## Documents\nUndocumented.\n"
        "## Run and verify\nRun git diff --check after recovery.\n"
        f"## In flight\nTask: {json.dumps(task)}\nWriter owns unmerged patch in {repo}.\n"
        f"Sequence from {source}: inspection done, verify the patch next.\n"
        "## Open questions and limitations\nPublication unconfirmed.\n"
        "## Next useful action\nRecover patch before verification.\n"
    )
    (repo / ".gitignore").write_text(".devkit/transient/\n")
    git(repo, "add", ".gitignore", ".devkit/adaptive-dev.md")
    git(repo, "commit", "-qm", "handoff")
    scratch = ".devkit/transient/adaptive/batch/notes"
    assert ignored_paths(repo, [scratch]) == {scratch}
    (repo / scratch).parent.mkdir(parents=True)
    (repo / scratch).write_text("private-scratchpad")
    (repo / "patch").write_text("unfinished")
    proof = _proof()
    proof["task_context"] = ACTIVE | {"evidence": [task]}
    _bind(repo, proof)
    assert _ok(_invoke(repo, HOST, "context refresh"))["request"] == proof["request"]

    receiver = repo.parent / "other" / repo.name
    git(repo, "clone", "-q", str(repo), str(receiver))
    _denied(_invoke(receiver, HOST, "context refresh"))
    received = (receiver / ".devkit/adaptive-dev.md").read_text()
    assert "private-" not in received
    evidence = json.loads(received.split("Task: ")[1].splitlines()[0])
    continuation = ACTIVE | {"evidence": [evidence]}
    assert _ok(_invoke(receiver, HOST, "config task-approach", continuation))["task"] == task
    assert f"Writer owns unmerged patch in {repo}" in received and "Recover patch before verification" in received
    assert "Keep the index unchanged" in received and "git diff --check" in received
    assert f"Sequence from {source}" in received and not (receiver / "patch").exists()
    _denied(_invoke(receiver, HOST, REFRESH, proof))
    assert not (receiver / ".git/devkit-context").exists() and not (receiver / scratch).exists()
    assert (repo / scratch).read_text() == "private-scratchpad"
    assert dirty_paths(repo) == ["patch"] and dirty_paths(receiver) == []


def test_removing_delegate_checkout_keeps_host_handoff(repo, linked):
    host = _proof()
    initial = _bind(repo, host)
    source = git(linked, "rev-parse", "HEAD").strip()
    assert git(repo, "rev-parse", "HEAD").strip() == source
    handoff = {
        "progress": f"README review returned at {source}, still applicable because HEAD is unchanged",
        "next_action": "Verify the review",
        "evidence": [source],
    }
    _ok(_invoke(repo, HOST, SAVE, host | initial | {"changes": handoff}))
    saved = _ok(_invoke(repo, HOST, "context refresh --evidence"))
    assert handoff.items() <= saved.items()
    git(repo, "worktree", "remove", str(linked))
    git(repo, "worktree", "add", "--detach", str(linked), source)
    _denied(_invoke(linked, HOST, "context refresh"))
    _denied(_invoke(linked, HOST, REFRESH, host))
    assert _ok(_invoke(repo, HOST, "context refresh --evidence")) == saved


def test_reported_collision_is_scoped_and_withdrawn_with_last_binding(repo: Path, linked: Path, monkeypatch) -> None:
    host = _proof()
    version = _bind(repo, host)
    second = _proof("second")
    _bind(linked, second)
    other = _proof("other")
    _bind(repo, other, thread="other-thread")
    report = host | version | {"shared": True}
    for change, error in (
        ({"revision": 1}, STALE),
        ({"confirmed": False}, UNVERIFIED),
        ({"role": "host"}, "ARGUMENT_INVALID"),
        ({"caller": HOST}, "ARGUMENT_INVALID"),
    ):
        result = _invoke(repo, HOST, "context bind", report | change)
        _denied(result, error)
        if error == STALE:
            fix = json.loads(result.stdout)["error"]["advisory"]["fix"]
            assert "shared or uncertain" in fix and "stop reads" in fix and "independent handoff" in fix
            assert "distinct thread with read permission" in fix
    _denied(_invoke(repo, "alien", "context bind", report))
    before = _ok(_invoke(repo, HOST, "context refresh"))
    assert before["generation"] == version["generation"]
    directory = repo / ".git/devkit-context"
    saved = {path: path.read_bytes() for path in directory.glob("*.json")}
    assert _ok(_invoke(repo, HOST, "context bind", report)) == {"shared": True}
    for text in (True, False):
        _denied(_invoke(repo, HOST, "context refresh", text=text))
        _denied(_invoke(repo, HOST, REFRESH, host, text=text))
    _denied(_invoke(repo, HOST, SAVE, host | version | {"changes": {"progress": "unverified"}}))
    new = _proof("new") | {"name": "new", "brief": "another", "completion": "done"}
    _denied(_invoke(repo, HOST, "context bind", new))
    assert saved == {path: path.read_bytes() for path in directory.glob("*.json")}
    assert _ok(_invoke(repo, "other-thread", "context refresh"))["assignment"] == "other"
    assert _ok(_invoke(linked, HOST, "context refresh"))["assignment"] == "second"
    with monkeypatch.context() as env:
        env.setenv("GIT_DIR", str(repo / ".git"))
        env.setenv("GIT_WORK_TREE", str(repo))
        _denied(_invoke(linked, "other-thread", "context refresh"))
    stop = host | version | {"stopped": True}
    assert _ok(_invoke(repo, HOST, "context retire", stop)) == {"retired": True}
    assert not list(directory.glob("*.hold"))
    _denied(_invoke(repo, HOST, "context refresh"))
    assert _bind(repo, host)["generation"] != version["generation"]
    _denied(_invoke(repo, HOST, "context retire", stop), STALE)
    assert _ok(_invoke(repo, HOST, "context refresh"))["assignment"] == "host"


_REPORT = {"progress": "private-baseline-checked", "evidence": ["https://example.invalid/private-baseline"]}


def _check_direction(root, proof, expected):
    for command, payload in (
        ("context refresh", None),
        (REFRESH, proof),
        (f"context refresh private-{proof['assignment']}-name", None),
        ("context refresh --tag docs", None),
        ("context refresh --detail", None),
        (REFRESH + " --evidence", proof),
    ):
        result = _invoke(root, HOST, command, payload)
        view = _ok(result)
        assert "obsolete" not in result.stdout
        if "--tag" in command:
            (view,) = view["contexts"]
        assert expected.items() <= view.items()
        if expected.get("completion_status") == "reconfirm":
            assert "completion" not in view
        assert view["request"] == proof["request"] and "pending" not in view
        if "--detail" in command or "--evidence" in command:
            assert view["brief"] == view["instruction"]
            assert view["progress"] == _REPORT["progress"]
        else:
            assert "brief" not in view and view["progress_hint"] == "--detail --offset 0"
            assert "progress" not in view and _REPORT["progress"] not in result.stdout
        if "--evidence" in command:
            assert view["evidence"] == _REPORT["evidence"]
        else:
            assert "evidence" not in view and _REPORT["evidence"][0] not in result.stdout


def test_host_checkpoint_replaces_staging_and_resolves_outstanding_separately(repo):
    host = _proof()
    initial = _bind(repo, host, tags=["docs"], brief="Stage README (obsolete)", completion="Index updated (obsolete)")
    old = dict(next_action="Stage obsolete edit", pending="Stage obsolete file?", outstanding="Stage obsolete patch")
    version = _ok(_invoke(repo, HOST, SAVE, host | initial | {"changes": old | _REPORT}))
    correction = dict(instruction="Do not stage", rationale="User owns index", next_action="Inspect unstaged diff")
    _denied(_invoke(repo, HOST, SAVE, host | version | {"changes": correction}), "ARGUMENT_INVALID")
    current = _ok(_invoke(repo, HOST, SAVE, host | version | {"changes": correction | {"outstanding": "Review B"}}))
    _denied(_invoke(repo, HOST, SAVE, host | version | {"changes": old}), STALE)
    direction = correction | {"completion_status": "reconfirm"}
    _check_direction(repo, host, direction | current | {"outstanding": "Review B"})
    _ok(_invoke(repo, HOST, SAVE, host | current | {"changes": {"outstanding": None}}))
    resolved = _ok(_invoke(repo, HOST, "context refresh"))
    assert "outstanding" not in resolved and direction.items() <= resolved.items()


def test_bare_refresh_recovers_a_correction_among_independent_notes(repo):
    host = _proof()
    other = _proof("second")
    initial = _bind(repo, host, tags=["urgent"], brief="Stage README", completion="Index updated")
    _bind(repo, other, brief="Run checks", completion="Tests pass")
    changes = {
        "instruction": "Leave the index alone",
        "rationale": "User will stage",
        "next_action": "Inspect unstaged changes",
        "outstanding": "Wait for a fresh review",
    }
    current = _ok(_invoke(repo, HOST, SAVE, host | initial | {"changes": changes}))
    # The first new process has only its checkout and thread, with no task ID, name or receipt.
    recovered = _ok(_invoke(repo, HOST, "context refresh"))
    assert recovered["page"]["total"] == 2
    rows = {row["assignment"]: row for row in recovered["contexts"]}
    assert changes.items() <= rows["host"].items()
    assert rows["second"]["brief"] == "Run checks"
    assert "Stage README" not in str(recovered) and "Index updated" not in str(recovered)
    assert _ok(_invoke(repo, HOST, "context refresh --tag urgent"))["contexts"] == [rows["host"]]
    detail = _ok(_invoke(repo, HOST, "context refresh private-host-name --detail"))
    assert current.items() <= detail.items() and detail["completion_status"] == "reconfirm"
    _denied(_invoke(repo, HOST, SAVE, host | initial | {"changes": {"progress": "obsolete report"}}), STALE)
    assert _ok(_invoke(repo, HOST, "context refresh")) == recovered


@pytest.mark.contract("CAP-DIST-working-context#preserve-conclusions")
def test_retire_uses_preserved_version_even_when_preview_sees_later_save(repo):
    proof = _proof()
    version = _bind(repo, proof)
    r1 = _ok(_invoke(repo, HOST, SAVE, proof | version | {"changes": {"progress": "checked"}}))
    preserved = _ok(_invoke(repo, HOST, "context refresh --detail"))
    assert preserved["revision"] == 1 and r1.items() <= preserved.items()
    delayed = proof | r1 | {"changes": {"pending": "private-late-question"}}
    r2 = _ok(_invoke(repo, HOST, SAVE, delayed))
    stop = proof | {"stopped": True}
    assert _ok(_invoke(repo, HOST, "context retire --preview", stop)) == r2
    _denied(_invoke(repo, HOST, "context retire", stop | r1), STALE)
    latest = _ok(_invoke(repo, HOST, "context refresh --detail"))
    assert latest["revision"] == 2 and latest["pending"] == "private-late-question"
    assert latest["generation"] == preserved["generation"] and latest["progress"] == preserved["progress"]


def test_direct_host_uses_retained_checkout_for_notes(repo, linked):
    root = f" --workspace-root {os.path.relpath(repo, linked)}"
    proof = _proof()
    changes = {"progress": "private-check", "next_action": "Review diff"}
    payload = proof | {"brief": "Inspect", "completion": "Report", "changes": changes}
    receipt = _ok(_invoke(linked, HOST, "context bind" + root, payload))
    assert receipt["revision"] == 0
    _denied(_invoke(linked, HOST, "context refresh"))
    row = _ok(_invoke(linked, HOST, "context refresh" + root))
    assert row == _ok(_invoke(repo, HOST, "context refresh"))
    assert row["name"] == proof["assignment"] and row["next_action"] == changes["next_action"]
    assert changes.items() <= _ok(_invoke(linked, HOST, "context refresh --detail" + root)).items()
    _denied(_invoke(linked, "other-thread", "context refresh" + root))
    stop = proof | receipt | {"stopped": True}
    _denied(_invoke(linked, HOST, "context retire", stop))
    assert _ok(_invoke(linked, HOST, "context retire" + root, stop)) == {"retired": True}
    _denied(_invoke(repo, HOST, "context refresh"))
