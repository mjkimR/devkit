"""Installed handler checks in disposable projects."""

from __future__ import annotations

import json
import os
import shlex
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
from click.testing import CliRunner
from devkit_dist.cli import cli
from devkit_dist.features.host import HookEvent, HookResponse, InspectHost
from devkit_dist.features.host.usecases.runner import load_handler

BUNDLE = "context-reminder"
HOOKS = ".codex/hooks.json"
CONFIG = ".devkit/config.toml"
RECEIPT = ".devkit/installation.json"
COMMAND = "devkit host hook --host codex --asset context-reminder:refresh"


def _run(root: Path, *args: str) -> None:
    result = CliRunner().invoke(cli, [*args, "--workspace-root", str(root)])
    assert result.exit_code == 0, result.output


@pytest.fixture
def project(tmp_path: Path) -> Path:
    root = (tmp_path / "project").resolve()
    (root / ".devkit").mkdir(parents=True)
    (root / CONFIG).write_text('agents = ["codex"]\n')
    _run(root, "sync")
    assert not (root / HOOKS).exists()
    return root


def test_opt_in_replay_and_removal_preserve_foreign_state(project: Path, tmp_path: Path) -> None:
    path = project / HOOKS
    path.parent.mkdir(exist_ok=True)
    local = path.with_name("config.toml")
    settings = 'approval_policy = "on-request"\n[projects.local]\ntrust_level = "trusted"\n'
    local.write_text(settings)
    foreign = {"matcher": "startup", "hooks": [{"type": "command", "command": "foreign"}]}
    original = {"hooks": {"SessionStart": [foreign]}}
    path.write_text(json.dumps(original))
    _run(project, "add", BUNDLE, "--dry-run")
    assert json.loads(path.read_bytes()) == original and BUNDLE not in (project / CONFIG).read_text()
    _run(project, "add", BUNDLE)
    saved = path.read_bytes()
    group = {"matcher": "^compact$", "hooks": [{"type": "command", "command": COMMAND, "timeout": 10}]}
    assert json.loads(saved)["hooks"]["SessionStart"] == [foreign, group]
    _run(project, "sync")
    assert path.read_bytes() == saved

    clone = tmp_path / "clone"
    shutil.copytree(project, clone, ignore=shutil.ignore_patterns(".codex", ".agents", "managed", "transient"))
    _run(clone, "sync", "--locked")
    assert json.loads((clone / HOOKS).read_bytes())["hooks"]["SessionStart"] == [group]
    assert not (clone / ".codex/config.toml").exists()
    assert (clone / RECEIPT).read_bytes() == (project / RECEIPT).read_bytes()
    # Another checkout receives only the new tracked files. Its ignored hooks still include the group.
    (clone / HOOKS).write_bytes(saved)
    _run(project, "remove", BUNDLE)
    assert json.loads(path.read_bytes()) == original and local.read_text() == settings
    assert not InspectHost().execute(project).hooks

    for tracked in (CONFIG, RECEIPT):
        shutil.copyfile(project / tracked, clone / tracked)
    _run(clone, "sync")
    _run(clone, "sync", "--check")
    assert not InspectHost().execute(clone).hooks
    assert (clone / HOOKS).read_bytes() == saved
    retained = json.loads(saved)
    groups = retained["hooks"]["SessionStart"]
    assert groups.count(group) == 1
    groups.remove(group)
    assert retained == original


def test_dropping_codex_deselects_only_the_registration(project: Path) -> None:
    _run(project, "add", BUNDLE)
    config = project / CONFIG
    config.write_text(config.read_text().replace('"codex"', '"claude-code"'))
    _run(project, "sync")
    assert BUNDLE in config.read_text()
    assert not InspectHost().execute(project).hooks
    assert not json.loads((project / HOOKS).read_bytes())["hooks"]


@pytest.mark.parametrize(
    "source", [None, "startup", "resume", "clear", "fork", "COMPACT", "compact\n", ["compact"], {}]
)
def test_only_exact_compaction_returns_context(source: object) -> None:
    handler = load_handler(BUNDLE)
    payload = {} if source is None else {"source": source}
    for host, event, fields in (
        ("codex", "SessionStart", payload),
        ("other", "SessionStart", {"source": "compact"}),
        ("codex", "Stop", {"source": "compact"}),
    ):
        assert handler(HookEvent(host, event, Path("/absent"), "context-reminder:refresh", fields)) == HookResponse()


def test_compact_needs_only_the_source_and_never_opens_storage(project: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    handler = load_handler(BUNDLE)
    event = HookEvent("codex", "SessionStart", project, "context-reminder:refresh", {"source": "compact"})
    with monkeypatch.context() as scoped:
        scoped.setattr(Path, "open", lambda *args, **kwargs: pytest.fail("unexpected file access"))
        cue = handler(event).additional_context
        scoped.setenv("CODEX_THREAD_ID", "private-thread")
        for role in ("host", "delegate"):
            fields = {"source": "compact", "role": role, "assignment": "private-assignment"}
            claimed = HookEvent("codex", "SessionStart", project, "context-reminder:refresh", fields)
            assert handler(claimed).additional_context == cue
    assert cue and cue.startswith("For the Host only.") and len(cue) < 300
    assert "If permitted" in cue and "uv run devkit context refresh" in cue and "independently before acting" in cue


def test_installed_command_returns_only_the_cue_for_concurrent_callers(project: Path) -> None:
    _run(project, "add", BUNDLE)
    directory = project / ".git/devkit-context"
    directory.mkdir(parents=True)
    note = directory / "private.json"
    note.write_text("private-canary")
    note.chmod(0)
    env = os.environ.copy()
    env.pop("CODEX_THREAD_ID", None)
    args = shlex.split(COMMAND)
    args[0] = str(Path(sys.executable).with_name("devkit"))

    def invoke(session: str):
        payload = {"cwd": str(project), "hook_event_name": "SessionStart", "source": "compact", "session_id": session}
        result = subprocess.run(
            args, input=json.dumps(payload), cwd=project, env=env, capture_output=True, text=True, timeout=30
        )
        assert result.returncode == 0 and result.stderr == "" and "private" not in result.stdout
        return json.loads(result.stdout)

    with ThreadPoolExecutor(max_workers=2) as pool:
        outputs = list(pool.map(invoke, ["private-one", "private-two", "private-one"]))
    cue = load_handler(BUNDLE)(HookEvent("codex", "SessionStart", project, "", {"source": "compact"}))
    assert (
        outputs
        == [{"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": cue.additional_context}}] * 3
    )
    assert InspectHost().execute(project).hooks[0]["last_received"] is None
    assert not (project / ".devkit/transient/host").exists()
    note.chmod(0o600)
    assert list(directory.iterdir()) == [note] and note.read_text() == "private-canary"
