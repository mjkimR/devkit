"""Exercise public dispatch commands without contacting agents or the network."""

import base64
import hashlib
import json
import stat
import time
from pathlib import Path

import pytest
from dispatchsupport.peer import Peer

_BLACK = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAAAAAA6fptVAAAACklEQVR4nGNgAAAAAgABSK+kcQAAAABJRU5ErkJggg=="
_WHITE = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAAAAAA6fptVAAAACklEQVR4nGP4DwABAQEAsTj2FAAAAABJRU5ErkJggg=="


@pytest.fixture
def peer(tmp_path: Path) -> Peer:
    fixture = Peer(tmp_path)
    fixture.install()
    return fixture


def test_help_and_local_inspection_without_node(tmp_path: Path) -> None:
    cli = Peer(tmp_path)
    assert "compare" in cli.output("--help")
    assert cli.call("status")["runs"] == []
    result = cli.call("run", "--target", "pi", "--prompt", "hello", exit_code=1)
    assert result["results"][0]["code"] == "DISPATCH_SETUP"
    assert cli.call("status", result["run_id"])["results"] == result["results"]


def test_profile_binding_privacy_and_setup_failure(peer: Peer) -> None:
    args = ("run", "--target", "@visual", "--prompt", "review")
    report = peer.call(*args)
    (result,) = report["results"]
    reply = json.loads(result["text"])
    assert reply["argv"] == [str(peer.bin / "pi-acp")]
    assert reply["pi"] == str(peer.bin / "pi") and reply["codex"] is None
    assert reply["model"] == result["model"] == "vision"
    assert result["code"] == "DISPATCH_OK" and not result["partial"]
    text = peer.output("status", report["run_id"])
    for fact in (report["run_id"], result["attempt_id"], result["path"]):
        assert fact in text
    state = peer.home / ".local/state/devkit/dispatch"
    for path in state.rglob("*"):
        assert stat.S_IMODE(path.stat().st_mode) == (0o700 if path.is_dir() else 0o600)
        if path.is_file():
            assert b"private-marker" not in path.read_bytes()

    (peer.bin / "pi-acp").unlink()
    assert peer.call(*args, exit_code=1)["results"][0]["code"] == "DISPATCH_SETUP"
    assert len(peer.turns()) == 1


def test_refusals_precede_any_launch(peer: Peer) -> None:
    jobs = [{"target": "pi", "prompt": "ok"}, {"target": "pi", "prompt": "bad", "command": "pi"}]
    (peer.project / "jobs.json").write_text(json.dumps(jobs))
    for args in (
        ("parallel", "--file", "jobs.json"),
        ("run", "--target", "unknown", "--prompt", "test"),
        ("run", "--target", "@visual", "--model", "other", "--prompt", "test"),
        ("compare", "--preset", "review", "--target", "pi", "--prompt", "test"),
    ):
        assert peer.call(*args, exit_code=2)["error"]["code"] == "DISPATCH_INPUT"
    assert peer.turns() == []
    assert peer.call("status", "--recent")["runs"] == []


def test_preset_overlaps_three_peers_with_identical_ordered_images(peer: Peer) -> None:
    for name, data in (("a", _BLACK), ("b", _WHITE)):
        (peer.project / name).write_bytes(base64.b64decode(data))
    report = peer.call(
        "compare", "--preset", "review", "--prompt", "barrier", "--image", "a", "--image", "b", exit_code=1
    )
    results = report["results"]
    assert [(r["index"], r["target"], r["model"]) for r in results] == [
        (0, "@visual", "vision"),
        (1, "claude", None),
        (2, "codex", None),
    ]
    assert [r["code"] for r in results] == ["DISPATCH_OK", "DISPATCH_TRANSPORT", "DISPATCH_OK"]
    left, right = (json.loads(results[index]["text"]) for index in (0, 2))
    assert (left["opinion"], right["opinion"]) == ("left", "right")
    assert right["codex"] == str(peer.bin / "codex") and right["pi"] is None
    turns = peer.turns()
    assert len(turns) == 3
    for turn in turns:
        assert turn["text"] == "barrier"
        assert turn["attachments"] == [{"mediaType": "image/png", "data": data} for data in (_BLACK, _WHITE)]


def test_parallel_timeout_checkpoints_only_turn_text(peer: Peer) -> None:
    jobs = [{"target": "antigravity", "prompt": "left"}, {"target": "pi", "prompt": "partial"}]
    (peer.project / "jobs.json").write_text(json.dumps(jobs))
    started = time.monotonic()
    report = peer.call("parallel", "--file", "jobs.json", "--timeout", "2", exit_code=1)
    assert time.monotonic() - started < 7
    first, second = report["results"]
    assert (first["text"], first["code"], first["partial"]) == ("left", "DISPATCH_OK", False)
    assert (second["text"], second["code"], second["partial"]) == ("partial", "DISPATCH_TIMEOUT", True)
    (peer.bin / "node").unlink()
    assert peer.call("status", report["run_id"])["results"] == [first, second]


def test_stop_one_attempt_then_recover_the_other_after_owner_loss(peer: Peer) -> None:
    with peer.start("compare", "--target", "pi", "--target", "pi", "--prompt", "partial", "--timeout", "30") as owner:
        deadline = time.monotonic() + 10
        while True:
            if time.monotonic() >= deadline:
                pytest.fail("both prompts must reach the runtime and publish partial text")
            runs = peer.call("status")["runs"]
            if runs:
                run_id = runs[0]["run_id"]
                first, second = peer.call("status", run_id)["results"]
                if first["text"] == second["text"] == "partial":
                    break
            time.sleep(0.05)
        resume = ("resume", second["session_id"], "--prompt", "refused")
        assert peer.call(*resume, exit_code=2)["error"]["code"] == "DISPATCH_BUSY"
        assert peer.call("stop", first["attempt_id"])["state"] == "requested"
        deadline = time.monotonic() + 8
        while time.monotonic() < deadline:
            stopped, active = peer.call("status", run_id)["results"]
            if stopped["state"] == "stopped":
                assert stopped["code"] == "DISPATCH_STOPPED" and active["state"] == "running"
                break
            time.sleep(0.05)
        else:
            pytest.fail("targeted attempt did not stop")
        owner.kill()
        owner.wait(timeout=5)

    assert peer.call("status")["runs"] == []
    assert peer.call("status", "--recent")["runs"][0]["run_id"] == run_id
    stopped, lost = peer.call("status", run_id)["results"]
    assert stopped["state"] == "stopped" and lost["code"] == "DISPATCH_INTERRUPTED"
    assert lost["text"] == "partial" and lost["partial"] and lost["cancellation"] == "unknown"
    assert peer.call("stop", first["attempt_id"])["state"] == "terminal"
    assert peer.call("stop", second["attempt_id"])["state"] == "interrupted"
    assert peer.call(*resume, exit_code=2)["error"]["code"] == "DISPATCH_BUSY"
    assert len(peer.turns()) == 2


def test_resume_reuses_exact_backend_with_fresh_inputs_and_output(peer: Peer) -> None:
    start = peer.call("run", "--target", "@visual", "--prompt", "initial")
    first = start["results"][0]
    session = first["session_id"]
    (peer.project / "image").write_bytes(base64.b64decode(_BLACK))
    follow = peer.call("resume", session, "--prompt", "follow", "--image", "image")
    second = follow["results"][0]
    assert start["run_id"] != follow["run_id"] and first["attempt_id"] != second["attempt_id"]
    assert second["session_id"] == session
    before, after = (json.loads(result["text"]) for result in (first, second))
    assert after["resumed"] and before["backend"] == after["backend"]
    assert before["cwd"] == after["cwd"] and after["model"] == "vision"
    assert after["text"] == "follow" and after["attachments"] == [{"mediaType": "image/png", "data": _BLACK}]
    turns = peer.turns()
    assert len(turns) == 2 and turns[0]["output"] != turns[1]["output"]
    for name in ("pi", "pi-acp"):
        executable = peer.bin / name
        original = executable.rename(peer.bin / f"{name}-original")
        executable.symlink_to(peer.bin / "agy")
        refused = peer.call("resume", session, "--prompt", "refused", exit_code=2)
        assert refused["error"]["code"] == "DISPATCH_SESSION"
        original.replace(executable)
    unknown = peer.call("resume", "0" * 32, "--prompt", "refused", exit_code=2)
    assert unknown["error"]["code"] == "DISPATCH_UNKNOWN"
    assert peer.turns() == turns


def test_unsupported_resume_never_replaces_a_session(peer: Peer) -> None:
    first = peer.call("run", "--target", "pi", "--prompt", "unsupported-resume")["results"][0]
    result = peer.call("resume", first["session_id"], "--prompt", "refused", exit_code=1)["results"][0]
    assert result["session_id"] == first["session_id"] and result["code"] == "DISPATCH_SESSION"
    assert [turn["text"] for turn in peer.turns()] == ["unsupported-resume"]


def test_artifacts_are_verified_private_copies_or_explicit_failures(peer: Peer) -> None:
    png = base64.b64decode(_BLACK)
    (peer.project / "image.png").write_bytes(png)
    jobs = [
        {"target": "pi", "prompt": "image", "images": ["image.png"], "expect": "image"},
        {"target": "pi", "prompt": "file", "expect": "file"},
        *({"target": "pi", "prompt": prompt, "expect": "file"} for prompt in ("stale", "linked", "oversized", "left")),
        {"target": "pi", "prompt": "artifacts", "images": ["image.png"], "expect": "image"},
    ]
    (peer.project / "jobs.json").write_text(json.dumps(jobs))
    results = peer.call("parallel", "--file", "jobs.json", exit_code=1)["results"]
    for result, data in zip(results[:2], (png, b"fresh"), strict=True):
        assert result["code"] == "DISPATCH_OK"
        (artifact,) = result["artifacts"]
        path = Path(artifact["path"])
        assert path.read_bytes() == data and stat.S_IMODE(path.stat().st_mode) == 0o600
        assert artifact["sha256"] == hashlib.sha256(data).hexdigest() and artifact["size"] == len(data)
        assert all(path.parent != Path(turn["output"]) for turn in peer.turns())
    for result, reason in zip(results[2:5], ("unavailable", "unsafe_file", "oversize"), strict=True):
        assert result["code"] == "DISPATCH_ARTIFACT"
        assert result["artifacts"] == [{"kind": "file", "reason": reason}]
    assert results[5]["code"] == "DISPATCH_MISSING"
    assert results[6]["code"] == "DISPATCH_ARTIFACT"
    assert {"kind": "image", "reason": "invalid_png"} in results[6]["artifacts"]
