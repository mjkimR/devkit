"""What sync, remove and status report to a consumer: configuration writes, fresh-clone notices, the host files sync
leaves alone, overrides a removed bundle leaves behind, and the agent-facing command form."""

from __future__ import annotations

import json
import subprocess
from contextlib import contextmanager
from pathlib import Path

import pytest
from click.testing import CliRunner
from devkit_dist.features.distribution.services.installation.config import update_config
from devkit_dist.features.distribution.services.installation.discovery import InstalledBundle
from devkit_dist.features.distribution.services.installation.workspace import SEEN_BUNDLES
from devkit_dist.features.distribution.usecases import commands as operations
from devkit_dist.features.distribution.usecases.commands import AddSelection, RemoveSelection, SyncSelection
from devkit_dist.features.distribution.usecases.override_commands import create_override
from devkit_dist.features.distribution.usecases.sync import sync_project
from devkit_dist.features.project.repositories.receipt import CONFIG_PATH, OVERRIDES_PATH
from distsupport.distribution import cli, instruction, write_bundle

MANIFEST = """schema = 1
name = "{name}"
version = "0.1.0"
default_preset = "all"
[[assets]]
id = "guide"
kind = "instruction"
source = "guide.md"
"""


def _bundle(tmp_path: Path, name: str) -> InstalledBundle:
    return write_bundle(
        tmp_path / f"{name}-source", MANIFEST.format(name=name), {"guide.md": instruction("guide")}, package=name
    )


@pytest.fixture
def installed(tmp_path: Path) -> list[InstalledBundle]:
    return [_bundle(tmp_path, "team"), _bundle(tmp_path, "extra")]


@pytest.fixture
def project(tmp_path: Path) -> Path:
    root = tmp_path / "consumer"
    root.mkdir()
    return root


@pytest.fixture
def discovered(monkeypatch: pytest.MonkeyPatch, installed: list[InstalledBundle]) -> list[InstalledBundle]:
    @contextmanager
    def found():
        yield installed

    monkeypatch.setattr(operations, "discover_bundles", found)
    return installed


def _git(root: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True)


# --- the configuration a selection command writes -------------------------------------------------------------------


@pytest.mark.contract("CAP-DIST-sync-and-transactions#pre-flight")
def test_a_first_selection_lists_the_configuration_it_creates(discovered: list[InstalledBundle], project: Path) -> None:
    preview = AddSelection().execute(project, {"team": [""]}, dry_run=True)
    assert (CONFIG_PATH, "create") in [(item.path, item.action) for item in preview.actions]
    assert not (project / CONFIG_PATH).exists()
    added = AddSelection().execute(project, {"team": [""]})
    assert (CONFIG_PATH, "create") in [(item.path, item.action) for item in added.actions]
    assert (project / CONFIG_PATH).exists()
    again = SyncSelection().execute(project, agents=["codex"])
    assert (CONFIG_PATH, "update") in [(item.path, item.action) for item in again.actions]
    assert CONFIG_PATH not in [item.path for item in SyncSelection().execute(project, agents=["codex"]).actions]


def test_sync_text_names_the_configuration_it_creates(discovered: list[InstalledBundle], project: Path) -> None:
    result = CliRunner().invoke(cli, ["sync", "--agent", "codex", "--dry-run", "-w", str(project)])
    assert result.exit_code == 0, result.output
    assert f"[CHANGE: create {CONFIG_PATH}]" in result.stdout


# --- notices of a fresh clone ---------------------------------------------------------------------------------------


def test_locked_sync_never_announces_unselected_bundles(installed: list[InstalledBundle], project: Path) -> None:
    update_config(project, presets={"team": ["all"]})
    first = sync_project(project, installed)
    assert [notice.code for notice in first.notices] == ["BUNDLE_UNSELECTED"]
    (project / SEEN_BUNDLES).unlink()  # a fresh clone has no record of what it was told
    locked = sync_project(project, installed, locked=True)
    assert [notice.code for notice in locked.notices] == []
    assert [item.bundle for item in locked.unselected] == ["extra"]


def test_command_suggestions_use_the_agent_facing_invocation(installed: list[InstalledBundle], project: Path) -> None:
    update_config(project, presets={"team": ["all"]})
    (notice,) = sync_project(project, installed).notices
    assert notice.fix == "uv run devkit add extra"
    assert notice.details[0].startswith("uv run devkit add extra  (package extra;")


# --- remove ---------------------------------------------------------------------------------------------------------


def test_remove_names_the_overrides_it_leaves(discovered: list[InstalledBundle], project: Path) -> None:
    AddSelection().execute(project, {"team": [""], "extra": [""]})
    create_override(project, discovered, "team:guide")
    removed = RemoveSelection().execute(project, ("team",))
    (notice,) = [notice for notice in removed.notices if notice.code == "OVERRIDE_RETAINED"]
    assert notice.target_files == (f"{OVERRIDES_PATH}/team/",)
    assert notice.level.name == "NOTICE" and notice.exit_code == 0
    assert (project / OVERRIDES_PATH / "team/guide.md").exists()
    plain = RemoveSelection().execute(project, ("extra",))
    assert "OVERRIDE_RETAINED" not in [notice.code for notice in plain.notices]


# --- host MCP files sync never touches ------------------------------------------------------------------------------

HOST_MCP_FILES = (".mcp.json", ".codex/config.toml", ".agents/mcp_config.json")


@pytest.fixture
def clone(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    root = tmp_path / "clone"
    root.mkdir()
    _git(root, "init", "-b", "main")
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    monkeypatch.setenv("CODEX_HOME", str(tmp_path / "codex"))
    return root


def test_sync_writes_no_host_mcp_registration(discovered: list[InstalledBundle], clone: Path) -> None:
    # SPEC-remove-mcp AC-03: every sync mode leaves the host MCP files alone and reports no MCP code.
    update_config(clone, presets={"team": ["all"]}, agents=["claude-code", "codex", "antigravity"])
    for mode in ([], ["--locked"], ["--check"]):
        for output in (["--format", "json"], []):
            result = CliRunner().invoke(cli, ["sync", *mode, *output, "-w", str(clone)])
            assert result.exit_code == 0, result.output
            assert "MCP_" not in result.output and "[MCP_REGISTRATION:" not in result.output
            if output:
                report = json.loads(result.stdout)
                assert not [path for path in (item["path"] for item in report.get("actions", [])) if "mcp" in path]
            assert [path for path in HOST_MCP_FILES if (clone / path).exists()] == []
    assert not (clone / ".devkit/transient/mcp").exists()
    retired = CliRunner().invoke(cli, ["sync", "--registrations-only", "-w", str(clone)])
    assert retired.exit_code == 2 and "No such option '--registrations-only'" in retired.stderr


def test_sync_leaves_existing_host_mcp_entries_unchanged(discovered: list[InstalledBundle], clone: Path) -> None:
    # SPEC-remove-mcp AC-03 and Assumption 2: an entry an earlier sync wrote stays byte-identical; the user deletes it.
    seeded = {
        ".mcp.json": '{"mcpServers": {"devkit": {"command": "python"}, "other": {"command": "x"}}}\n',
        ".codex/config.toml": '[mcp_servers.devkit]\ncommand = "python"\n',
        ".agents/mcp_config.json": '{"mcpServers": {"devkit": {"command": "python"}}}\n',
    }
    for path, text in seeded.items():
        (clone / path).parent.mkdir(parents=True, exist_ok=True)
        (clone / path).write_text(text)
    update_config(clone, presets={"team": ["all"]}, agents=["claude-code", "codex", "antigravity"])
    for mode in ([], ["--locked"], ["--check"]):
        result = CliRunner().invoke(cli, ["sync", *mode, "-w", str(clone)])
        assert result.exit_code == 0, result.output
        assert {path: (clone / path).read_text() for path in seeded} == seeded


def test_no_installed_package_declares_a_host_service_entry_point() -> None:
    # SPEC-remove-mcp AC-05: the devkit.host.services group that fed the MCP runtime is gone from every package.
    from importlib.metadata import entry_points

    assert list(entry_points(group="devkit.host.services")) == []


def test_check_skips_the_post_sync_preview_that_dry_run_runs(
    discovered: list[InstalledBundle], project: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from devkit.advisory import Level
    from devkit_dist.features.distribution.models.errors import PostSyncNotice
    from devkit_dist.features.distribution.usecases import sync as sync_module

    update_config(project, presets={"team": ["all"], "extra": ["all"]})
    sync_project(project, discovered)
    previews: list[Path] = []

    def preview(root: Path, result: dict) -> list:
        previews.append(root)
        return [PostSyncNotice("gate hooks would change").with_level(Level.WARNING)]

    monkeypatch.setattr(sync_module, "run_post_sync_preview", preview)
    check = CliRunner().invoke(cli, ["sync", "--check", "--strict", "-w", str(project)])
    assert check.exit_code == 0, check.output
    assert previews == [] and "gate hooks would change" not in check.stderr
    dry = CliRunner().invoke(cli, ["sync", "--dry-run", "-w", str(project)])
    assert dry.exit_code == 0 and len(previews) == 1 and "gate hooks would change" in dry.stderr
