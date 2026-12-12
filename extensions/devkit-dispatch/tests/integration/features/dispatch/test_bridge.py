"""Run the packaged bridge against the acpx protocol double without a live peer."""

import json
import select
import shutil
import subprocess
from pathlib import Path

import pytest

_TESTS = Path(__file__).resolve().parents[3]
_BRIDGE = _TESTS.parent / "src/devkit_dispatch/features/dispatch/repositories/bridge.mjs"
_RUNTIME = _TESTS / "support/dispatchsupport/runtime.mjs"
_NODE = shutil.which("node")
pytestmark = pytest.mark.skipif(_NODE is None, reason="optional Node runtime is absent")


def _run(
    tmp_path: Path,
    prompt: str,
    *,
    backend: str | None = None,
    model: str | None = None,
    gate: str = "go",
    cancel: str | None = None,
    runtime: Path = _RUNTIME,
) -> list[dict[str, str]]:
    assert _NODE is not None
    request = {
        "runtime": str(runtime),
        "agent": "pi",
        "argv": ["/trusted/bin/peer with spaces", "--acp"],
        "cwd": str(tmp_path),
        "attempt_id": "first",
        "backend": backend,
        "model": model,
        "prompt": prompt,
        "images": ["YQ==", "Yg=="],
        "timeout": 3,
    }
    with subprocess.Popen(
        [_NODE, str(_BRIDGE)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env={"HOME": str(tmp_path), "DISPATCH_OUTPUT_DIR": str(tmp_path)},
        text=True,
    ) as process:
        assert process.stdin and process.stdout and process.stderr
        try:
            print(json.dumps(request), file=process.stdin, flush=True)
            assert select.select([process.stdout], [], [], 5)[0]
            first = json.loads(process.stdout.readline())
            messages = [first]
            if first["type"] == "ready":
                if gate == "eof":
                    process.stdin.close()
                else:
                    print(json.dumps({"type": gate}), file=process.stdin, flush=True)
            if cancel:
                assert select.select([process.stdout], [], [], 5)[0]
                messages.append(json.loads(process.stdout.readline()))
                if cancel == "eof":
                    process.stdin.close()
                else:
                    print('{"type":"cancel"}', file=process.stdin, flush=True)
            process.wait(timeout=5)
            messages.extend(json.loads(line) for line in process.stdout)
            assert process.stderr.read() == ""
            assert process.returncode == (0 if messages[-1]["type"] == "done" else 1)
            return messages
        finally:
            if process.poll() is None:
                process.kill()


@pytest.mark.parametrize("backend", [None, "previous"])
def test_prompt_window_and_explicit_inputs(tmp_path: Path, backend: str | None) -> None:
    prompt = "한 줄\nsecond line"
    ready, chunk, done = _run(tmp_path, prompt, backend=backend, model="review")
    assert ready == {"type": "ready", "backend": backend or ready["backend"]}
    assert ready["backend"] and ready["backend"] != "wrong"
    assert chunk["type"] == "text"
    assert json.loads(chunk["text"]) == {
        "agent": "pi",
        "argv": ["/trusted/bin/peer with spaces", "--acp"],
        "cwd": str(tmp_path),
        "model": "review",
        "text": prompt,
        "attachments": [{"mediaType": "image/png", "data": data} for data in ("YQ==", "Yg==")],
        "backend": ready["backend"],
        "resumed": backend is not None,
        "pi": None,
        "codex": None,
    }
    assert done == {"type": "done", "stopReason": "end_turn"}


@pytest.mark.parametrize("backend", ["mismatch", "missing", "no-resume"])
def test_resume_refusal_has_no_ready_or_prompt(tmp_path: Path, backend: str) -> None:
    assert _run(tmp_path, "left", backend=backend) == [{"type": "error", "code": "DISPATCH_SESSION"}]


def test_setup_and_model_errors_are_redacted(tmp_path: Path) -> None:
    assert _run(tmp_path, "left", runtime=tmp_path / "absent") == [{"type": "error", "code": "DISPATCH_SETUP"}]
    assert _run(tmp_path, "left", model="unsupported") == [{"type": "error", "code": "DISPATCH_MODEL"}]


@pytest.mark.parametrize("control", ["cancel", "eof"])
def test_cancel_before_and_during_prompt(tmp_path: Path, control: str) -> None:
    ready, error = _run(tmp_path, "file", gate=control)
    assert ready["type"] == "ready"
    assert error == {"type": "error", "code": "DISPATCH_STOPPED"}
    assert not (tmp_path / "output.txt").exists()
    _, partial, done = _run(tmp_path, "partial", cancel=control)
    assert partial == {"type": "text", "text": "partial"}
    assert done == {"type": "done", "stopReason": "cancelled"}


@pytest.mark.parametrize("prompt", ["offline", "unmatched", "failed", "unwritten", "shutdown-failure"])
def test_transport_requires_delivery_reply_result_and_cleanup(tmp_path: Path, prompt: str) -> None:
    messages = _run(tmp_path, prompt)
    assert messages[-1] == {"type": "error", "code": "DISPATCH_TRANSPORT"}
    if prompt in {"failed", "unmatched"}:
        assert messages[1]["type"] == "text"
    assert "private-marker" not in json.dumps(messages)


def test_only_structured_candidates_reach_owner(tmp_path: Path) -> None:
    image = {"type": "artifact", "kind": "image", "data": "YQ=="}
    invalid = {"type": "artifact", "kind": "invalid"}
    assert _run(tmp_path, "image")[1:-1] == [image]
    assert _run(tmp_path, "artifacts")[1:-1] == [
        image,
        {"type": "artifact", "kind": "file", "path": "report.txt"},
        {"type": "artifact", "kind": "image", "path": "render.png"},
        {"type": "artifact", "kind": "file", "data": "YQ=="},
        image,
        {"type": "artifact", "kind": "image", "data": "iVBORw=="},
        invalid,
        invalid,
    ]
