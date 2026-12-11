"""Workspace sync and status report skills installed both in the workspace and globally (``GLOBAL_SKILL_OVERLAP``)."""

from __future__ import annotations

import json
from contextlib import contextmanager
from pathlib import Path

import pytest
from click.testing import CliRunner, Result
from devkit_dist.features.distribution.models.layout import GLOBAL_LAYOUT
from distsupport.distribution import cli, write_bundle

SKILL = "---\nname: {name}\ndescription: A standalone skill.\n---\nBody.\n"
CONTRACT = """---
role: helper
title: Helper
description: Helps anywhere.
hosts:
  claude-code: native
  codex: native
  antigravity: native
---
Helper prompt.
"""
MANIFEST = """schema = 1
name = "team"
version = "0.1.0"
default_preset = "mine"
[[assets]]
id = "alpha"
kind = "skill"
source = "skills/alpha"
[[assets]]
id = "beta"
kind = "skill"
source = "skills/beta"
[[assets]]
id = "helper"
kind = "subagent"
source = "subagents/helper.md"
[presets.mine]
assets = ["alpha", "beta", "helper"]
"""
FILES = {
    "skills/alpha/SKILL.md": SKILL.format(name="alpha"),
    "skills/beta/SKILL.md": SKILL.format(name="beta"),
    "subagents/helper.md": CONTRACT,
}
GLOBAL_FILES = (".claude/skills/alpha/SKILL.md", ".gemini/config/skills/beta/SKILL.md", ".claude/agents/helper.md")


@pytest.fixture
def workspace(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    found = [write_bundle(tmp_path / "team", MANIFEST, FILES, package="team-content")]

    @contextmanager
    def discovered():
        yield found

    monkeypatch.setattr("devkit_dist.features.distribution.usecases.commands.discover_bundles", discovered)
    root = tmp_path / "project"
    (root / ".devkit").mkdir(parents=True)
    (root / ".devkit/config.toml").write_text(
        'schema = 1\nagents = ["claude-code", "codex"]\n[presets]\nteam = "mine"\n'
    )
    return root


def global_receipt(home: Path, files: tuple[str, ...] = GLOBAL_FILES) -> Path:
    path = home / GLOBAL_LAYOUT.receipt
    path.parent.mkdir(parents=True, exist_ok=True)
    record = {"sha256": "0" * 64, "mode": 0o644}
    path.write_text(
        json.dumps(
            {
                "schema": 1,
                "packages": [],
                "selection": {"agents": ["antigravity", "claude-code"], "presets": {}},
                "assets": [],
                "files": {name: record for name in files},
            }
        )
    )
    return path


def run(*args: str) -> Result:
    return CliRunner().invoke(cli, list(args))


def overlaps(output: str) -> list[dict]:
    notices = json.loads(output)["notices"]
    return [{**item, **item.get("advisory", {})} for item in notices if item["code"] == "GLOBAL_SKILL_OVERLAP"]


def test_sync_check_and_status_name_skills_in_both_scopes(workspace: Path, global_home: Path) -> None:
    global_receipt(global_home)
    result = run("sync", "-w", str(workspace), "--format", "json")
    assert result.exit_code == 0, result.output
    (notice,) = overlaps(result.output)
    assert notice["level"] == "NOTICE"
    assert notice["message"] == "skills installed both in this workspace and globally: alpha, beta"
    assert notice["details"] == [
        "alpha: .claude/skills/alpha and ~/.claude/skills/alpha",
        "beta: .agents/skills/beta and ~/.gemini/config/skills/beta",
    ]
    assert "helper" not in json.dumps(notice)
    check = run("sync", "-w", str(workspace), "--check", "--format", "json")
    assert check.exit_code == 0, check.output
    assert len(overlaps(check.output)) == 1
    status = run("status", "-w", str(workspace))
    assert status.exit_code == 0, status.output
    assert len(overlaps(status.output)) == 1


@pytest.mark.parametrize("state", ["absent", "unparsable", "linked"])
def test_an_unreadable_global_receipt_changes_nothing(
    state: str, workspace: Path, global_home: Path, tmp_path: Path
) -> None:
    if state == "unparsable":
        global_receipt(global_home).write_text("{not json")
    elif state == "linked":
        elsewhere = tmp_path / "dotfiles"
        global_receipt(elsewhere)
        (global_home / ".config").symlink_to(elsewhere / ".config")
    result = run("sync", "-w", str(workspace), "--format", "json")
    assert result.exit_code == 0, result.output
    assert overlaps(result.output) == []
    status = run("status", "-w", str(workspace))
    assert status.exit_code == 0 and overlaps(status.output) == []


def test_codex_global_skills_overlap_the_shared_workspace_directory(workspace: Path, global_home: Path) -> None:
    global_receipt(global_home, (".agents/skills/alpha/SKILL.md",))
    result = run("sync", "-w", str(workspace), "--format", "json")
    (notice,) = overlaps(result.output)
    assert notice["details"] == ["alpha: .agents/skills/alpha and ~/.agents/skills/alpha"]


def test_a_home_that_cannot_be_determined_reports_nothing(monkeypatch: pytest.MonkeyPatch) -> None:
    from devkit_dist.features.distribution.services.installation.global_scope import overlap_notices

    def missing() -> Path:
        raise RuntimeError("Could not determine home directory.")

    monkeypatch.setattr("devkit_dist.features.distribution.repositories.home.user_home", missing)
    assert overlap_notices([".claude/skills/alpha/SKILL.md"]) == []
