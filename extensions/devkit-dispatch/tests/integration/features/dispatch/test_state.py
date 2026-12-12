"""Real private records, cross-process owner loss and exact resume (AC-03/04/05/07)."""

from __future__ import annotations

import json
import stat
import subprocess
import sys
from dataclasses import asdict, replace
from pathlib import Path
from uuid import uuid4

import pytest
from devkit_dispatch.features.dispatch.models import Failure, Job, Launch, Result
from devkit_dispatch.features.dispatch.repositories.state import Store

_JOB = Job("@visual", "pi", "model", "prompt-secret", ("image-secret",), "image")
_LAUNCH = Launch("/node", "/runtime", ["/pi-acp"], {"PI_ACP_PI_COMMAND": "/pi", "TOKEN": "env-secret"})


@pytest.fixture
def store(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Store:
    monkeypatch.setenv("HOME", str(tmp_path))
    return Store()


def _result(session_id: str, index: int = 0) -> Result:
    return Result(index, _JOB.target, _JOB.model, uuid4().hex, session_id)


def test_ordered_live_status_stop_and_final_publication(store: Store, tmp_path: Path) -> None:
    reader = Store()
    with store.session(None) as first, store.session(None) as second:
        a, b = _result(first.id), _result(second.id, 1)
        with store.run([a, b]) as run_id:
            assert reader.status(run_id, False) == {"run_id": run_id, "results": [asdict(a), asdict(b)]}
            assert reader.stop(b.attempt_id) == {"attempt_id": b.attempt_id, "state": "requested"}
            assert store.stopping(b.attempt_id) and not store.stopping(a.attempt_id)
            first.bind(_JOB, _LAUNCH)
            first.submit("external")
            first.resolve()
            with pytest.raises(Failure, match="DISPATCH_BUSY"), reader.session(first.id):
                pytest.fail("second writer entered before publication")
            a.state, a.code, a.text = "succeeded", "DISPATCH_OK", "완료"
            store.save(a)
            assert reader.stop(a.attempt_id)["state"] == "terminal"
            assert not store.stopping(a.attempt_id)
            active = {"attempt_id": b.attempt_id, "session_id": b.session_id, "state": "running"}
            assert reader.status(None, False) == {"runs": [{"run_id": run_id, "results": [active]}]}
            b.state, b.code = "stopped", "DISPATCH_STOPPED"
            store.save(b)
        assert reader.status(None, False) == {"runs": []}
        assert reader.status(run_id, False)["results"] == [asdict(a), asdict(b)]
    root = tmp_path / ".local/state/devkit/dispatch"
    for path in [root, *root.rglob("*")]:
        assert stat.S_IMODE(path.stat().st_mode) == (0o700 if path.is_dir() else 0o600)
        if path.is_file():
            assert "secret" not in path.read_text(encoding="utf-8")


def test_abrupt_owner_loss_preserves_checkpoint_and_fences_submission(store: Store) -> None:
    script = """
import os
from uuid import uuid4
from devkit_dispatch.features.dispatch.models import Job, Launch, Result
from devkit_dispatch.features.dispatch.repositories.state import Store

store = Store()
with store.session(None) as one, store.session(None) as two:
    a = Result(0, "pi", None, uuid4().hex, one.id)
    b = Result(1, "pi", None, uuid4().hex, two.id)
    with store.run([a, b]) as run_id:
        one.bind(Job("pi", "pi", None, "", (), None), Launch("/node", "/runtime", ["/pi-acp"], {}))
        one.submit("external")
        a.text = "partial"
        store.save(a)
        print(run_id, flush=True)
        os._exit(0)
"""
    run_id = subprocess.check_output([sys.executable, "-c", script], text=True, timeout=10).strip()
    a, b = store.status(run_id, False)["results"]
    assert a["text"] == "partial" and a["partial"]
    assert a["code"] == b["code"] == "DISPATCH_INTERRUPTED"
    assert a["cancellation"] == "unknown" and not b["partial"]
    assert store.status(None, False)["runs"] == []
    assert store.status(None, True)["runs"][0]["results"][1]["state"] == "interrupted"
    assert store.stop(a["attempt_id"])["state"] == "interrupted"
    assert not store.stopping(a["attempt_id"])
    assert json.loads(Path(a["path"]).read_text(encoding="utf-8"))["state"] == "running"
    with pytest.raises(Failure, match="DISPATCH_BUSY"), store.session(a["session_id"]):
        pytest.fail("unresolved submission resumed")


def test_exact_binding_survives_failed_resume(store: Store) -> None:
    with store.session(None) as session, store.run([_result(session.id)]):
        session.bind(_JOB, _LAUNCH)
        session.submit("external")
        session.resolve()
    followup = replace(_JOB, prompt="new input", images=(), expect=None)
    for launch in (
        replace(_LAUNCH, argv=["/other"]),
        replace(_LAUNCH, env={"PI_ACP_PI_COMMAND": "/other"}),
        replace(_LAUNCH, runtime="/other"),
        replace(_LAUNCH, node="/other"),
    ):
        with store.session(session.id) as resumed, pytest.raises(Failure, match="DISPATCH_SESSION"):
            resumed.bind(followup, launch)
    with store.session(session.id) as resumed, pytest.raises(Failure, match="DISPATCH_SESSION"):
        resumed.bind(replace(followup, model="other"), _LAUNCH)
    with store.session(session.id) as resumed, pytest.raises(Failure, match="DISPATCH_SESSION"):
        resumed.bind(followup, _LAUNCH)
        resumed.submit("replacement")
    with store.session(session.id) as resumed, store.run([_result(resumed.id)]):
        assert resumed.previous == replace(followup, prompt="")
        assert resumed.backend == "external" and resumed.cwd == session.cwd
        resumed.bind(followup, _LAUNCH)
        resumed.submit("external")
        resumed.resolve()
    session.cwd.rename(session.cwd.with_name("old"))
    session.cwd.mkdir(mode=0o700)
    with store.session(session.id) as resumed, pytest.raises(Failure, match="DISPATCH_SESSION"):
        resumed.bind(followup, _LAUNCH)


def test_recent_twenty_by_creation_and_atomic_replacement(store: Store) -> None:
    ids = []
    for _ in range(21):
        with store.session(None) as session, store.run([result := _result(session.id)]) as run_id:
            ids.append(run_id)
            path = Path(result.path)
            with path.open(encoding="utf-8") as previous:
                result.text = "next checkpoint"
                store.save(result)
                assert json.load(previous)["text"] == ""
            assert store.status(run_id, False)["results"][0]["text"] == result.text
    assert [run["run_id"] for run in store.status(None, True)["runs"]] == ids[:0:-1]


@pytest.mark.parametrize("invalid", ["", "..", "../" + "a" * 32, "/tmp", "a" * 32, "z" * 32])
def test_refuse_unknown_and_path_ids(store: Store, invalid: str) -> None:
    with pytest.raises(Failure, match="DISPATCH_UNKNOWN"):
        store.status(invalid, False)
    with pytest.raises(Failure, match="DISPATCH_UNKNOWN"):
        store.stop(invalid)
    with pytest.raises(Failure, match="DISPATCH_UNKNOWN"), store.session(invalid):
        pytest.fail("unknown session was accepted")


@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("backend", None),
        ("backend", " "),
        ("backend", 1),
        ("binding", {}),
        ("outstanding", 0),
        ("attempt_id", ".."),
        ("binding.job", []),
        ("binding.argv", "pi"),
        ("binding.device", False),
        ("binding.pi", 5),
    ],
)
def test_corrupt_session_never_opens_as_new(store: Store, key: str, value: object) -> None:
    with store.session(None) as session, store.run([_result(session.id)]):
        session.bind(_JOB, _LAUNCH)
        session.submit("known")
        session.resolve()
    path = session.cwd.parent / "session.json"
    record = json.loads(path.read_text(encoding="utf-8"))
    if key.startswith("binding."):
        record["binding"][key.split(".")[1]] = value
    else:
        record[key] = value
    path.write_text(json.dumps(record), encoding="utf-8")
    with pytest.raises(Failure, match="DISPATCH_"), store.session(session.id):
        pytest.fail("corrupt session was accepted")


def test_invalid_checkpoint_is_refused_and_stale_owner_cannot_republish(store: Store) -> None:
    with store.session(None) as session, store.run([result := _result(session.id)]) as run_id:
        pass
    with pytest.raises(Failure, match="DISPATCH_SESSION"):
        store.save(result)
    for invalid in ("{", "{}", "[]"):
        Path(result.path).write_text(invalid, encoding="utf-8")
        with pytest.raises(Failure, match="DISPATCH_SETUP"):
            store.status(run_id, False)
        with pytest.raises(Failure, match="DISPATCH_SETUP"):
            store.stop(result.attempt_id)


def test_relative_home_does_not_write_to_checkout(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("HOME", "relative")
    with pytest.raises(Failure, match="DISPATCH_SETUP"):
        Store()
    assert not (tmp_path / "relative").exists()
