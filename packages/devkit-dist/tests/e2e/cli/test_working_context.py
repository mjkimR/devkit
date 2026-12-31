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


def _proof(repo: Path, root: Path, assignment="patch-file", role="writer", caller="writer-thread"):
    return {
        "task_context": ACTIVE,
        "project": str(repo / ".git"),
        "worktree": str(root),
        "request": "private-request",
        "assignment": assignment,
        "role": role,
        "scope": f"private-{role}-scope",
        "caller": caller,
        "confirmed": True,
    }


def _bind(root, proof, **brief):
    binding = {key: value for key, value in proof.items() if key != "confirmed"}
    binding.update(
        host=HOST,
        authorized=True,
        name=f"private-{proof['role']}-name",
        completion="private-check-passes",
        brief=f"private-{proof['role']}-brief",
    )
    receipt = _ok(_invoke(root, HOST, "context bind", binding | brief))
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
    host = _proof(repo, repo, "host", "host", HOST)
    writer = _proof(repo, linked)
    reader = _proof(repo, repo, "review", "reader", "review-thread")
    initial = _bind(repo, host)
    draft = _bind(linked, writer)
    read_only = _bind(repo, reader)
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
    evidence = ["https://example.invalid/private-writer-evidence"]
    progress = {
        "next_action": "private-writer-run-tests",
        "evidence": evidence,
        "instruction": "private-writer-test-only",
        "rationale": "private-writer-decision",
    }
    with ThreadPoolExecutor(max_workers=3) as pool:
        first = pool.submit(_invoke, repo, HOST, SAVE, host | version | {"changes": correction})
        second = pool.submit(_invoke, linked, writer["caller"], SAVE, writer | draft | {"changes": progress})
        review = pool.submit(_invoke, repo, reader["caller"], REFRESH, reader)
    assert _ok(first.result()) == version | {"revision": 2}
    current = _ok(second.result())
    assert current == draft | {"revision": 1}
    view = _ok(review.result())
    assert view["brief"] == "private-reader-brief"
    assert "private-host" not in review.result().stdout and "private-writer" not in review.result().stdout
    _denied(_invoke(repo, reader["caller"], SAVE, reader | read_only | {"changes": progress}))
    assert _ok(_invoke(repo, reader["caller"], REFRESH, reader)) == view

    # Each new process starts with an independent brief and no remembered receipt.
    recovered = _ok(_invoke(repo, HOST, REFRESH, host))
    assert correction.items() <= recovered.items()
    assert "stage the edit" not in str(recovered) and "private-writer" not in str(recovered)
    own = _ok(_invoke(linked, writer["caller"], REFRESH, writer))
    assert own["next_action"] == progress["next_action"] and "evidence" not in own
    assert "private-host" not in str(own) and "private-reader" not in str(own)
    assert _ok(_invoke(linked, writer["caller"], REFRESH + " --evidence", writer))["evidence"] == evidence
    folder = repo / ".git/devkit-context"
    snapshot = {path: path.read_bytes() for path in folder.iterdir()}
    for root, proof, detail in ((repo, host, recovered), (repo, reader, view), (linked, writer, own)):
        native = _ok(_invoke(root, proof["caller"], "context refresh"))
        assert "Verify" in native["reminder"] and native == detail
        assert TASK.items() <= native.items() and native["request"] == proof["request"]
        assert not {"progress", "evidence", "tags"} & native.keys()
        with subprocess.Popen(
            [sys.executable, "-m", "devkit_dist", "context", "refresh"],
            cwd=root,
            env=os.environ | {"CODEX_THREAD_ID": proof["caller"]},
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        ) as process:
            assert process.wait(timeout=10) == 0
            stdout, stderr = process.communicate()
            assert not stderr and detail.get("next_action", detail["brief"]).encode() in stdout
            assert b"stage the edit" not in stdout
    assert snapshot == {path: path.read_bytes() for path in folder.iterdir()}

    edits = [writer | current | {"changes": {"progress": f"private-version-{i}"}} for i in range(2)]
    with ThreadPoolExecutor(max_workers=2) as pool:
        attempts = [pool.submit(_invoke, linked, writer["caller"], SAVE, edit) for edit in edits]
    results = [attempt.result() for attempt in attempts]
    assert sorted(result.returncode for result in results) == [0, 2]
    winner = next(i for i, result in enumerate(results) if result.returncode == 0)
    assert _ok(results[winner]) == current | {"revision": 2}
    _denied(results[1 - winner], STALE)
    latest = _ok(_invoke(linked, writer["caller"], REFRESH + " --detail", writer))
    assert latest["progress"] == f"private-version-{winner}" and latest["revision"] == 2
    assert dirty_paths(repo) == dirty_paths(linked) == []


def test_ambiguous_shell_and_broken_storage_never_disclose_a_candidate(repo: Path, linked: Path) -> None:
    proof = _proof(repo, linked)
    thread = proof["caller"]
    initial = _bind(linked, proof)
    (record,) = (repo / ".git/devkit-context").glob("*.json")
    saved = record.read_bytes()
    _denied(_invoke(linked, None, "context refresh", proof, text=True))
    _denied(_invoke(linked, None, REFRESH, proof))
    _denied(_invoke(linked, HOST, REFRESH, proof))
    _denied(_invoke(repo, thread, REFRESH, proof | {"worktree": str(repo)}))
    _denied(_invoke(linked, thread, REFRESH, proof | {"confirmed": False}))
    conflict = ACTIVE | {"evidence": [TASK, TASK | {"origin": "/spec"}]}
    _denied(_invoke(linked, thread, REFRESH, proof | {"task_context": conflict}), "TASK_APPROACH_UNRESOLVED")
    assert record.read_bytes() == saved
    target = record.with_suffix(".saved")
    record.rename(target)
    record.symlink_to(target)
    changes = {"changes": {"progress": "private-resumed"}}
    _denied(_invoke(linked, thread, SAVE, proof | initial | changes), "PATH_UNSAFE")
    assert record.is_symlink() and target.read_bytes() == saved
    record.unlink()
    target.rename(record)
    view = _ok(_invoke(linked, thread, REFRESH, proof))
    assert view["brief"] == "private-writer-brief"
    refreshed = {key: view[key] for key in ("generation", "revision")}
    assert _ok(_invoke(linked, thread, SAVE, proof | refreshed | changes)) == initial | {"revision": 1}

    record.write_bytes(b'{"private-malformed":')
    for text in (False, True):
        _denied(_invoke(linked, thread, REFRESH, proof, text=text), "CONTEXT_UNAVAILABLE")
    assert record.read_bytes() == b'{"private-malformed":'


@pytest.mark.parametrize("operation", ["context bind --replace", "context retire"])
@pytest.mark.contract("CAP-DIST-working-context#conditional-mutation")
def test_lost_receipt_and_interrupted_work_require_new_preview(repo: Path, linked: Path, operation: str) -> None:
    proof = _proof(repo, linked)
    writer = proof["caller"]
    initial = _bind(linked, proof)
    pending = {"pending": "private-verify-publication-before-retry"}
    # Lose the acknowledgement after saving. The caller must reconcile before retrying.
    read_fd, write_fd = os.pipe()
    os.close(read_fd)
    try:
        lost = _invoke(linked, writer, SAVE, proof | initial | {"changes": pending}, stdout=write_fd)
    finally:
        os.close(write_fd)
    assert (lost.returncode, lost.stderr) == (2, "")
    (linked / "patch").write_text("unsaved in note")
    (linked / "foreign").write_text("another assignment")

    host = "returning-host"
    owner = {k: proof[k] for k in ("task_context", "project", "worktree", "request", "assignment")}
    owner.update(host=host, authorized=True, previous_caller=writer, stopped=True)
    preview = operation + " --preview"
    _denied(_invoke(linked, host, preview, owner | {"stopped": False}))
    observed = _ok(_invoke(linked, host, preview, owner))
    assert observed == initial | {"revision": 1}
    assert dirty_paths(linked) == ["foreign", "patch"]
    assert (linked / "patch").read_text() == "unsaved in note"
    assert git(linked, "diff", "--cached") == ""

    # Model a delayed checkpoint arriving between observation and apply.
    delayed = proof | observed | {"changes": {"progress": "private-late-edit"}}
    updated = _ok(_invoke(linked, writer, SAVE, delayed))
    assert updated == initial | {"revision": 2}
    apply = owner.copy()
    if operation == "context bind --replace":
        apply.update(
            caller="replacement",
            role="writer",
            scope=proof["scope"],
            name="private-writer-name",
            completion="verify the diff",
            brief="private-new-brief",
        )
    _denied(_invoke(linked, host, operation, apply | observed), STALE)
    latest = _ok(_invoke(linked, writer, REFRESH + " --detail", proof))
    assert latest["progress"] == "private-late-edit" and latest["pending"] == pending["pending"]
    fresh = _ok(_invoke(linked, host, preview, owner))
    assert fresh == updated
    receipt = _ok(_invoke(linked, host, operation, apply | fresh))
    _denied(_invoke(linked, writer, REFRESH, proof))
    _denied(_invoke(linked, writer, SAVE, delayed | fresh), STALE)
    if operation == "context retire":
        assert receipt == {"retired": True}
        rebound = _bind(linked, proof)
        assert rebound["generation"] != initial["generation"]
        _denied(_invoke(linked, writer, SAVE, delayed | initial), STALE)
        assert "pending" not in _ok(_invoke(linked, writer, REFRESH, proof))
    else:
        assert receipt["generation"] != initial["generation"] and receipt["revision"] == 0
        resumed = _ok(_invoke(linked, "replacement", REFRESH + " --detail", proof | {"caller": "replacement"}))
        assert resumed["brief"] == "private-new-brief" and "pending" not in resumed
        assert resumed["progress"] == "private-late-edit"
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

    proof = _proof(repo, repo, "host", "host", HOST) | {"task_context": continuation}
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
    proof = _proof(repo, repo)
    proof["task_context"] = ACTIVE | {"evidence": [task]}
    _bind(repo, proof)
    assert _ok(_invoke(repo, proof["caller"], "context refresh"))["request"] == proof["request"]

    receiver = repo.parent / "other" / repo.name
    git(repo, "clone", "-q", str(repo), str(receiver))
    _denied(_invoke(receiver, proof["caller"], "context refresh"))
    received = (receiver / ".devkit/adaptive-dev.md").read_text()
    assert "private-" not in received
    evidence = json.loads(received.split("Task: ")[1].splitlines()[0])
    continuation = ACTIVE | {"evidence": [evidence]}
    assert _ok(_invoke(receiver, HOST, "config task-approach", continuation))["task"] == task
    assert f"Writer owns unmerged patch in {repo}" in received and "Recover patch before verification" in received
    assert "Keep the index unchanged" in received and "git diff --check" in received
    assert f"Sequence from {source}" in received and not (receiver / "patch").exists()
    _denied(_invoke(receiver, proof["caller"], REFRESH, proof))
    local = _proof(receiver, receiver) | {"task_context": continuation}
    _denied(_invoke(receiver, proof["caller"], REFRESH, local))
    assert not (receiver / ".git/devkit-context").exists() and not (receiver / scratch).exists()
    assert (repo / scratch).read_text() == "private-scratchpad"
    assert dirty_paths(repo) == ["patch"] and dirty_paths(receiver) == []


def test_retired_checkout_path_recovers_no_assignment_but_parent_keeps_the_handoff(repo, linked):
    host = _proof(repo, repo, "host", "host", HOST)
    parent = _bind(repo, host)
    writer = _proof(repo, linked)
    child = _bind(linked, writer)
    source = git(linked, "rev-parse", "HEAD").strip()
    checks = {"progress": "private-draft", "next_action": "Review README", "evidence": [source]}
    report = _ok(_invoke(linked, writer["caller"], SAVE, writer | child | {"changes": checks}))
    stop = {key: writer[key] for key in ("task_context", "request", "assignment", "project", "worktree")}
    stop.update(host=HOST, authorized=True, previous_caller=writer["caller"], stopped=True)
    observed = _ok(_invoke(linked, HOST, "context retire --preview", stop))
    assert observed == report
    assert git(repo, "rev-parse", "HEAD").strip() == source
    handoff = {
        "progress": (
            f"{writer['assignment']} {report['generation']}:{report['revision']} {writer['scope']} "
            f"baseline checked at {source}, still applicable because HEAD is unchanged"
        ),
        "next_action": checks["next_action"],
        "evidence": checks["evidence"],
    }
    _ok(_invoke(repo, HOST, SAVE, host | parent | {"changes": handoff}))
    saved = _ok(_invoke(repo, HOST, "context refresh --evidence"))
    assert handoff.items() <= saved.items() and checks["progress"] not in str(saved)
    assert _ok(_invoke(linked, HOST, "context retire", stop | observed)) == {"retired": True}
    git(repo, "worktree", "remove", str(linked))
    git(repo, "worktree", "add", "--detach", str(linked), source)
    _denied(_invoke(linked, writer["caller"], "context refresh"))
    _denied(_invoke(linked, writer["caller"], REFRESH, writer))
    _denied(_invoke(linked, writer["caller"], SAVE, writer | report | {"changes": checks}), STALE)
    assert _ok(_invoke(repo, HOST, "context refresh --evidence")) == saved


def test_reported_collision_is_scoped_and_withdrawn_with_last_binding(repo: Path, linked: Path, monkeypatch) -> None:
    host = _proof(repo, repo, "host", "host", HOST)
    version = _bind(repo, host)
    writer = _proof(repo, linked, "child", "writer", HOST + "-child")
    _bind(linked, writer)
    reader = _proof(repo, repo, "review", "reader", "review-thread")
    _bind(repo, reader)
    report = {key: host[key] for key in ("task_context", "worktree", "project", "request", "assignment", "caller")}
    report.update(version, shared=True, host=HOST, authorized=True)
    for change, error in (
        ({"revision": 1}, STALE),
        ({"authorized": False}, UNVERIFIED),
        ({"role": "host"}, "ARGUMENT_INVALID"),
        ({"caller": "alien"}, UNVERIFIED),
    ):
        _denied(_invoke(repo, HOST, "context bind", report | change), error)
    _denied(_invoke(repo, "alien", "context bind", report | {"host": "alien"}))
    before = _ok(_invoke(repo, HOST, "context refresh"))
    assert before["generation"] == version["generation"]
    directory = repo / ".git/devkit-context"
    saved = {path: path.read_bytes() for path in directory.glob("*.json")}
    assert _ok(_invoke(repo, HOST, "context bind", report)) == {"shared": True}
    for text in (True, False):
        _denied(_invoke(repo, HOST, "context refresh", text=text))
        _denied(_invoke(repo, HOST, REFRESH, host, text=text))
    assert saved == {path: path.read_bytes() for path in directory.glob("*.json")}
    assert _ok(_invoke(repo, reader["caller"], "context refresh"))["role"] == "reader"
    assert _ok(_invoke(linked, writer["caller"], "context refresh"))["role"] == "writer"
    with monkeypatch.context() as env:
        env.setenv("GIT_DIR", str(repo / ".git"))
        env.setenv("GIT_WORK_TREE", str(repo))
        _denied(_invoke(linked, reader["caller"], "context refresh"))
    stop = {k: v for k, v in report.items() if k not in ("shared", "caller")}
    stop.update(stopped=True, previous_caller=HOST)
    assert _ok(_invoke(repo, HOST, "context retire", stop)) == {"retired": True}
    assert not list(directory.glob("*.hold"))
    _denied(_invoke(repo, HOST, "context refresh"))
    assert _bind(repo, host)["generation"] != version["generation"]
    _denied(_invoke(repo, HOST, "context retire", stop), STALE)
    assert _ok(_invoke(repo, HOST, "context refresh"))["assignment"] == "host"


DIRECTION = dict(
    instruction="Review Y only", rationale="User replaced X", completion="Y reported", next_action="inspect Y"
)


def _target(child):
    return {k: v for k, v in child.items() if k != "confirmed"} | dict(host=HOST, authorized=True)


_REPORT = {"progress": "private-baseline-checked", "evidence": ["https://example.invalid/private-baseline"]}


def _check_direction(root, proof, expected):
    # The first process after a missed message knows only its working directory and thread.
    for command, payload in (
        ("context refresh", None),
        (REFRESH, proof),
        (f"context refresh private-{proof['role']}-name", None),
        ("context refresh --tag docs", None),
        ("context refresh --detail", None),
        (REFRESH + " --evidence", proof),
    ):
        result = _invoke(root, proof["caller"], command, payload)
        view = _ok(result)
        assert "obsolete" not in result.stdout and "private-sibling" not in result.stdout
        if "--tag" in command:
            (view,) = view["contexts"]
        assert expected.items() <= view.items()
        if expected.get("completion_status") == "reconfirm":
            assert "completion" not in view
        assert view["request"] == proof["request"] and "pending" not in view
        if "--detail" in command or "--evidence" in command:
            assert view["progress"] == _REPORT["progress"]
        else:
            assert "progress" not in view and _REPORT["progress"] not in result.stdout
        if "--evidence" in command:
            assert view["evidence"] == _REPORT["evidence"]
        else:
            assert "evidence" not in view and _REPORT["evidence"][0] not in result.stdout


@pytest.mark.parametrize(
    ("brief", "completion", "explicit_instruction"),
    [
        ("Edit README (obsolete)", "Commit obsolete edit", True),
        ("Review README only", "Report findings", True),
        ("Review README only", "Report findings", False),
    ],
)
def test_replacement_and_live_correction_supersede_only_the_affected_work(
    repo, linked, brief, completion, explicit_instruction
):
    writer = _proof(repo, linked)
    initial = _bind(linked, writer, brief=brief, completion=completion)
    edits = dict(
        instruction="Edit README (obsolete)",
        rationale="obsolete request",
        next_action="Apply obsolete patch",
        pending="Publish obsolete patch?",
    )
    if not explicit_instruction:
        del edits["instruction"], edits["rationale"]
    old = _ok(_invoke(linked, writer["caller"], SAVE, writer | initial | {"changes": edits | _REPORT}))
    sibling = _proof(repo, linked, "B", "writer", "second")
    other = _bind(linked, sibling, tags=["docs"], brief="private-sibling")
    _ok(_invoke(linked, "second", SAVE, sibling | other | {"changes": {"progress": "private-sibling-result"}}))
    before = _ok(_invoke(linked, "second", "context refresh --detail"))

    replacement = writer | {"caller": "replacement"}
    review = dict(brief="Review README only", completion="Report findings")
    binding = _target(replacement) | review
    binding.update(previous_caller=writer["caller"], stopped=True, name="private-writer-name", tags=["docs"])
    receipt = _ok(_invoke(linked, HOST, "context bind --replace", binding | old))
    assert receipt["generation"] != old["generation"]
    _check_direction(linked, replacement, review | receipt)
    _denied(_invoke(linked, writer["caller"], "context refresh"))
    _denied(_invoke(linked, writer["caller"], SAVE, writer | old | {"changes": edits}), STALE)

    pair = {key: receipt[key] for key in ("generation", "revision")}
    target = _target(replacement) | pair | {"correction": DIRECTION}
    current = _ok(_invoke(linked, HOST, "context correct", target))
    late = replacement | pair | {"changes": {"progress": "obsolete review complete"}}
    _denied(_invoke(linked, "replacement", SAVE, late), STALE)
    masked = replacement | current | {"changes": {"next_action": "Apply obsolete patch"}}
    _denied(_invoke(linked, "replacement", SAVE, masked), "ARGUMENT_INVALID")
    _check_direction(linked, replacement, DIRECTION | current | {"brief": DIRECTION["instruction"]})
    assert _ok(_invoke(linked, "second", "context refresh --detail")) == before
    assert dirty_paths(linked) == []


def test_host_checkpoint_replaces_staging_and_resolves_outstanding_separately(repo):
    host = _proof(repo, repo, "host", "host", HOST)
    initial = _bind(repo, host, tags=["docs"], brief="Stage README (obsolete)", completion="Index updated (obsolete)")
    old = dict(next_action="Stage obsolete edit", pending="Stage obsolete file?", outstanding="Stage obsolete patch")
    version = _ok(_invoke(repo, HOST, SAVE, host | initial | {"changes": old | _REPORT}))
    correction = dict(instruction="Do not stage", rationale="User owns index", next_action="Inspect unstaged diff")
    proof = {key: host[key] for key in ("task_context", "request", "assignment", "confirmed")}
    current = _ok(_invoke(repo, HOST, SAVE, proof | version | {"changes": correction | {"outstanding": "Review B"}}))
    _denied(_invoke(repo, HOST, SAVE, proof | version | {"changes": old}), STALE)
    direction = correction | {"brief": correction["instruction"], "completion_status": "reconfirm"}
    _check_direction(repo, host, direction | current | {"outstanding": "Review B"})
    _ok(_invoke(repo, HOST, SAVE, proof | current | {"changes": {"outstanding": None}}))
    resolved = _ok(_invoke(repo, HOST, "context refresh"))
    assert "outstanding" not in resolved and direction.items() <= resolved.items()


@pytest.mark.parametrize("role", ["writer", "reader"])
def test_correct_before_first_input_free_read(repo, linked, role):
    proof = _proof(repo, linked, role=role, caller="child")
    original = _bind(linked, proof)
    sibling = _proof(repo, linked, "other", "reader", "private-sibling")
    _bind(linked, sibling)
    target = _target(proof)
    lost = _ok(_invoke(linked, HOST, "context correct --preview", target))
    assert lost == original
    updated = _ok(_invoke(linked, HOST, "context correct", target | lost | {"correction": DIRECTION}))
    assert updated == original | {"revision": 1}
    # No supplied task, confirmation, name, assignment or receipt after the missed message.
    first = _ok(_invoke(linked, "child", "context refresh"))
    assert DIRECTION.items() <= first.items() and first["task_id"] == TASK["task_id"]
    assert first["brief"] == DIRECTION["instruction"] and "private-sibling" not in str(first)
    text = _invoke(linked, "child", REFRESH, proof, text=True)
    assert text.returncode == 0 and all(value in text.stdout for value in DIRECTION.values())
    assert f"private-{role}-brief" not in text.stdout
    _denied(_invoke(linked, "child", REFRESH, proof | {"confirmed": False}))
    change = proof | {"changes": {"next_action": "X"}}
    _denied(_invoke(linked, "child", SAVE, change | original), STALE)
    if role == "reader":
        _denied(_invoke(linked, "child", SAVE, change | updated))
    second = DIRECTION | {"next_action": "recheck Y"}
    _ok(_invoke(linked, HOST, "context correct", target | updated | {"correction": second}))
    _denied(_invoke(linked, HOST, "context correct", target | updated | {"correction": DIRECTION}), STALE)
    assert second.items() <= _ok(_invoke(linked, "child", "context refresh")).items()


def test_live_correction_race_retirement_and_reuse(repo, linked):
    writer = _proof(repo, linked)
    version = _bind(linked, writer)
    other = _proof(repo, linked, "independent", "writer", "second")
    other_version = _bind(linked, other)
    target = _target(writer)
    update = target | version | {"correction": DIRECTION}
    save = writer | version | {"changes": {"next_action": "X"}}
    with ThreadPoolExecutor(max_workers=3) as pool:
        host = pool.submit(_invoke, linked, HOST, "context correct", update)
        local = pool.submit(_invoke, linked, writer["caller"], SAVE, save)
        sibling = pool.submit(
            _invoke, linked, "second", SAVE, other | other_version | {"changes": {"progress": "survives"}}
        )
    winner, loser = sorted([host.result(), local.result()], key=lambda r: r.returncode)
    assert _ok(winner) == version | {"revision": 1}
    _denied(loser, STALE)
    assert _ok(sibling.result()) == other_version | {"revision": 1}
    if host.result().returncode:
        observed = _ok(_invoke(linked, HOST, "context correct --preview", target))
        assert observed == version | {"revision": 1}
        _ok(_invoke(linked, HOST, "context correct", update | observed))
    current = _ok(_invoke(linked, writer["caller"], "context refresh"))
    assert DIRECTION.items() <= current.items()
    assert _ok(_invoke(linked, "second", "context refresh --detail"))["progress"] == "survives"
    stop = {k: v for k, v in target.items() if k not in {"caller", "role", "scope"}}
    stop.update(
        previous_caller=writer["caller"], stopped=True, generation=current["generation"], revision=current["revision"]
    )
    _ok(_invoke(linked, HOST, "context retire", stop))
    _denied(_invoke(linked, HOST, "context correct", update), STALE)
    _bind(linked, writer)
    _denied(_invoke(linked, HOST, "context correct", update), STALE)
    assert _ok(_invoke(linked, writer["caller"], "context refresh"))["brief"] == "private-writer-brief"
