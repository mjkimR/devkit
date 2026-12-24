"""A stub ``codex`` executable and the environment ``devkit codex`` reads, all under a test's temporary directory.

``CodexStub.install`` writes the stub, a models cache and the state directory under ``tmp_path`` and points
``DEVKIT_CODEX_BIN``, ``DEVKIT_CODEX_MODELS_CACHE``, ``DEVKIT_CODEX_STATE_DIR`` and ``HOME`` at them, so no test calls
the real Codex service or touches the real home directory. The stub appends each invocation (argv, prompt, cwd) as
one JSON line to ``calls`` and behaves by ``STUB_MODE``:

    ok            session thr-abc-123: a command item (its command and output are secrets), messages, turn completed
    hold          as ok, but waits for the STUB_RELEASE file before its final message
    quota         session thr-quota, a 429 on stderr, exit 1
    auth          session thr-auth, a 401 on stderr, exit 1
    fail          session thr-fail, stderr, exit 3
    fail_event    session thr-err, a turn.failed event, exit 0
    error_event   session thr-err, a top-level error event, exit 0
    invalid_line  session thr-bad, a line that is not JSON, exit 0
    array_line    session thr-bad, a JSON line that is not an object, exit 0
    unknown_event session thr-abc-123, an event of a new type among the ok events, exit 0
    slow          session thr-slow, records its PID and a TERM-ignoring child's in STUB_PIDS, then sleeps (for --timeout)
    daemon        as ok, but first leaves a detached child (its PID in STUB_PIDS) that keeps every inherited descriptor
    failed_command as ok, but the command item exits 1 (status failed) with 401/429 text in its output, exit 0
    corrupt_index as ok, then overwrites <--cd>/.git/index, so the end-of-run fingerprint cannot read Git
"""

from __future__ import annotations

import json
import os
import stat
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest
from coresupport.git import NO_BACKGROUND_MAINTENANCE

SECRET_COMMAND = "echo SECRET_COMMAND_TEXT"
SECRET_OUTPUT = "SECRET_OUTPUT_" * 50
SECRET_MESSAGE = "SECRET_INTERIM_MESSAGE"
FINAL_MESSAGE = "Verified result."
SESSION = "thr-abc-123"

STUB_SCRIPT = """\
import json
import os
import sys
import time

prompt = sys.stdin.read()
with open(os.environ["STUB_CALLS"], "a", encoding="utf-8") as handle:
    handle.write(json.dumps({"argv": sys.argv[1:], "prompt": prompt, "cwd": os.getcwd()}) + "\\n")

mode = os.environ.get("STUB_MODE", "ok")


def emit(event):
    print(json.dumps(event), flush=True)


def session(thread_id):
    emit({"type": "thread.started", "thread_id": thread_id})


if mode == "quota":
    session("thr-quota")
    print("Error: 429 rate limit exceeded", file=sys.stderr, flush=True)
    sys.exit(1)
if mode == "auth":
    session("thr-auth")
    print("Error: 401 Unauthorized: not logged in", file=sys.stderr, flush=True)
    sys.exit(1)
if mode == "fail":
    session("thr-fail")
    print("stub: something broke", file=sys.stderr, flush=True)
    sys.exit(3)
if mode == "fail_event":
    session("thr-err")
    emit({"type": "turn.failed", "error": {"message": "sandbox denied"}})
    sys.exit(0)
if mode == "error_event":
    session("thr-err")
    emit({"type": "error", "message": "stream disconnected"})
    sys.exit(0)
if mode == "invalid_line":
    session("thr-bad")
    print("this is not json", flush=True)
    sys.exit(0)
if mode == "array_line":
    session("thr-bad")
    print("[1, 2]", flush=True)
    sys.exit(0)
if mode == "slow":
    import signal
    import subprocess

    session("thr-slow")
    child = subprocess.Popen(
        [sys.executable, "-c", "import signal, time; signal.signal(signal.SIGTERM, signal.SIG_IGN); time.sleep(30)"]
    )
    if os.environ.get("STUB_PIDS"):
        with open(os.environ["STUB_PIDS"], "w", encoding="utf-8") as handle:
            handle.write(f"{os.getpid()} {child.pid}")
    time.sleep(30)
    sys.exit(0)

if mode == "daemon":
    import subprocess

    child = subprocess.Popen(
        [sys.executable, "-c", "import time; time.sleep(60)"],
        start_new_session=True,
        close_fds=False,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    with open(os.environ["STUB_PIDS"], "w", encoding="utf-8") as handle:
        handle.write(str(child.pid))

session("thr-abc-123")
emit({"type": "turn.started"})
item = {"id": "0", "type": "command_execution", "command": __COMMAND__, "status": "in_progress"}
emit({"type": "item.started", "item": item})
if mode == "failed_command":
    failed = {"aggregated_output": "Error: 401 Unauthorized; 429 rate limit exceeded", "exit_code": 1, "status": "failed"}
    emit({"type": "item.completed", "item": {**item, **failed}})
else:
    emit({"type": "item.completed", "item": {**item, "aggregated_output": __OUTPUT__, "exit_code": 0, "status": "completed"}})
if mode == "unknown_event":
    emit({"type": "brand.new.event", "payload": {"x": 1}})
emit({"type": "item.completed", "item": {"id": "1", "type": "agent_message", "text": __INTERIM__}})
if mode == "hold":
    deadline = time.monotonic() + 30
    while not os.path.exists(os.environ["STUB_RELEASE"]):
        if time.monotonic() >= deadline:
            sys.exit("the test did not release the Codex stub")
        time.sleep(0.01)
emit({"type": "item.completed", "item": {"id": "2", "type": "agent_message", "text": __FINAL__}})
emit({"type": "turn.completed", "usage": {"input_tokens": 1, "output_tokens": 1}})
if mode == "corrupt_index":
    workdir = sys.argv[sys.argv.index("--cd") + 1]
    with open(os.path.join(workdir, ".git", "index"), "wb") as handle:
        handle.write(b"this is not an index")
"""


def git(repo: Path, *args: str) -> str:
    """``git -C repo *args`` without inherited ``GIT_*`` variables or the user's global configuration."""
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")} | NO_BACKGROUND_MAINTENANCE
    env["GIT_CONFIG_GLOBAL"] = os.devnull
    env["GIT_CONFIG_NOSYSTEM"] = "1"
    completed = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=True, env=env)
    return completed.stdout


def init_repo(path: Path, *, commit: bool = True) -> Path:
    """A Git repository at ``path`` (resolved), with one commit of ``README.md`` unless ``commit`` is false."""
    path.mkdir(parents=True, exist_ok=True)
    root = path.resolve()
    git(root, "init", "-q", "-b", "main")
    git(root, "config", "user.email", "dev@example.com")
    git(root, "config", "user.name", "Dev")
    git(root, "config", "commit.gpgsign", "false")
    if commit:
        (root / "README.md").write_text("hi\n", encoding="utf-8")
        git(root, "add", "README.md")
        git(root, "commit", "-q", "-m", "init")
    return root


DEFAULT_MODELS: list[dict[str, Any]] = [
    {"slug": "gpt-6.2-astra", "visibility": "list", "supported_reasoning_levels": [{"effort": "high"}]},
    {"slug": "gpt-5-luna", "visibility": "list", "supported_reasoning_levels": ["medium", "high"]},
    {"slug": "gpt-6-luna", "visibility": "list", "supported_reasoning_levels": ["medium", "high"]},
    {"slug": "gpt-test", "visibility": "list"},
]


@dataclass
class CodexStub:
    """The installed stub; ``env`` is the environment a subprocess ``devkit codex`` needs."""

    root: Path
    executable: Path
    calls_path: Path
    cache: Path
    state: Path
    release: Path
    env: dict[str, str]

    @classmethod
    def install(cls, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> CodexStub:
        root = (tmp_path / "codex-stub").resolve()
        root.mkdir()
        executable = root / "codex"
        script = (
            STUB_SCRIPT.replace("__COMMAND__", repr(SECRET_COMMAND))
            .replace("__OUTPUT__", repr(SECRET_OUTPUT))
            .replace("__INTERIM__", repr(SECRET_MESSAGE))
            .replace("__FINAL__", repr(FINAL_MESSAGE))
        )
        executable.write_text(f"#!{sys.executable}\n{script}", encoding="utf-8")
        executable.chmod(executable.stat().st_mode | stat.S_IXUSR)
        home = root / "home"
        home.mkdir()
        stub = cls(
            root=root,
            executable=executable,
            calls_path=root / "calls.jsonl",
            cache=root / "models_cache.json",
            state=root / "state",
            release=root / "release",
            env={},
        )
        stub.write_cache(DEFAULT_MODELS)
        values = {
            "DEVKIT_CODEX_BIN": str(executable),
            "DEVKIT_CODEX_MODELS_CACHE": str(stub.cache),
            "DEVKIT_CODEX_STATE_DIR": str(stub.state),
            "HOME": str(home),
            "STUB_CALLS": str(stub.calls_path),
            "STUB_RELEASE": str(stub.release),
            "STUB_MODE": "ok",
        }
        for key, value in values.items():
            monkeypatch.setenv(key, value)
        for key in [key for key in os.environ if key.startswith("AGENTKIT_")]:
            monkeypatch.delenv(key)
        stub.env = {**os.environ}
        return stub

    def mode(self, monkeypatch: pytest.MonkeyPatch, mode: str) -> None:
        monkeypatch.setenv("STUB_MODE", mode)
        self.env["STUB_MODE"] = mode

    def write_cache(self, models: object) -> None:
        self.cache.write_text(json.dumps({"models": models} if isinstance(models, list) else models), encoding="utf-8")

    def calls(self) -> list[dict[str, Any]]:
        if not self.calls_path.exists():
            return []
        return [json.loads(line) for line in self.calls_path.read_text(encoding="utf-8").splitlines()]
