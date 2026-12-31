from __future__ import annotations

import json
import subprocess
from hashlib import sha256
from pathlib import Path
from typing import Any

import pytest
from click.testing import CliRunner
from devkit_dist.cli import cli
from docs_support.types import Write

from devkit_docs.features.documents.services.skeleton import seed_files

ROOT = "docs/README.md"
AREA = "docs/behavior/ux/README.md"
LEDGER = ".devkit/docs-skeleton.json"


def _report(root: Path, *args: str) -> dict[str, Any]:
    result = CliRunner().invoke(cli, ["docs", "skeleton", "-w", str(root), "--format", "json", *args])
    assert result.exit_code == 0, (result.output, result.exception)
    return json.loads(result.stdout)


def test_core_repair_only_creates_populated_guides(workspace: Path, write: Write) -> None:
    localized = write(ROOT, "던전 방랑자")
    write("docs/behavior/ux/game/UX-map.md", "Map")
    before = _report(workspace)
    assert before["files"] == [{"path": ROOT, "status": "unknown"}, {"path": AREA, "status": "missing"}]
    assert not (workspace / LEDGER).exists()
    assert not (workspace / AREA).exists()
    assert "던전" not in str(before)
    assert _report(workspace, "--fix")["created"] == 1
    seed = seed_files()[AREA]
    assert (workspace / AREA).read_bytes() == seed
    assert json.loads((workspace / LEDGER).read_text()) == {AREA: sha256(seed).hexdigest()}
    (workspace / AREA).write_text("custom")
    second = _report(workspace, "--fix", "--diff")
    assert second["created"] == 0
    assert "-던전 방랑자" in second["files"][0]["diff"]
    assert second["files"][1]["status"] == "customized"
    assert localized.read_text() == "던전 방랑자"
    assert (workspace / AREA).read_text() == "custom"
    assert not (workspace / "docs/direction").exists()


def test_compare_receipt_and_defer_full_creation(workspace: Path, write: Write) -> None:
    seeds = seed_files()
    update, both, missing, current = sorted(seeds)[:4]
    write(update, "old")
    write(both, "customized")
    write(current, seeds[current].decode())
    records = [
        {
            "bundle": "docs",
            "id": "docs-skeleton",
            "path": path,
            "baseline_sha256": "0" * 64 if path == update else sha256(b"old").hexdigest(),
        }
        for path in (update, both)
    ]
    records.append({"bundle": "docs", "id": "docs-skeleton", "path": missing})
    receipt = {
        "schema": 1,
        "packages": [],
        "selection": {"agents": [], "presets": {"docs": ["docs-skeleton"]}},
        "assets": [],
        "files": {},
        "seeded": records,
    }
    write(".devkit/installation.json", json.dumps(receipt))
    write(LEDGER, json.dumps({update: sha256(b"old").hexdigest()}))
    report = _report(workspace, "--fix")
    assert report["full"] and report["created"] == 0
    assert "devkit sync" in str(report["guidance"])
    statuses = {row["path"]: row["status"] for row in report["files"]}
    assert statuses[update] == "update"
    assert statuses[both] == "both_changed"
    assert statuses[missing] == "missing"
    assert statuses[current] == "current"
    assert "new" in statuses.values()
    assert not (workspace / missing).exists()
    assert (workspace / update).read_text() == "old"
    text = CliRunner().invoke(cli, ["docs", "skeleton", "-w", str(workspace), "--diff"])
    assert text.exit_code == 0
    assert f"[SEED: {update} status=update]" in text.stdout
    assert f"[DIFF: {both} " in text.stdout
    assert "created=0" in text.stdout


def test_repair_skips_links_and_directories(workspace: Path, write: Write) -> None:
    outside = write("outside/private.md", "private")
    write("docs/behavior/ux/game.md", "Game")
    (workspace / ROOT).symlink_to(outside)
    (workspace / AREA).mkdir()
    (workspace / "docs/reference").symlink_to(outside.parent)
    report = _report(workspace, "--fix", "--diff")
    assert report["created"] == 0
    assert all(row["status"] == "blocked" for row in report["files"])
    assert len(report["files"]) > 2
    assert outside.read_text() == "private" and "private" not in str(report)
    assert not (workspace / LEDGER).exists()


@pytest.mark.parametrize("link", [True, False])
def test_repair_preserves_unsafe_ledger(workspace: Path, write: Write, link: bool) -> None:
    write("docs/game.md", "Map")
    if link:
        (workspace / LEDGER).symlink_to(write("target", "{}"))
    else:
        write(LEDGER, "invalid")
    result = CliRunner().invoke(cli, ["docs", "skeleton", "-w", str(workspace), "--fix", "--format", "json"])
    assert result.exit_code != 0
    assert json.loads(result.stdout)["error"]["code"] == "DOCS_SKELETON_UNAVAILABLE"
    assert not (workspace / ROOT).exists()
    assert (workspace / LEDGER).read_text() == ("{}" if link else "invalid")


def test_core_skips_ignored_markdown(workspace: Path, write: Write) -> None:
    subprocess.run(["git", "init", "-q"], cwd=workspace, check=True)
    write(".gitignore", "docs/behavior/ux/generated/")
    write("docs/behavior/ux/generated/report.md", "Generated")
    write("docs/other.md", "Game")
    assert _report(workspace, "--fix")["files"] == [{"path": ROOT, "status": "created"}]
    assert not (workspace / AREA).exists()


def test_exclude_sources_and_targets(workspace: Path, write: Write) -> None:
    write(".devkit/config.toml", '[rules]\nexclude = ["docs/README.md", "docs/behavior/ux/game/**"]')
    write("docs/behavior/ux/game/map.md", "Map")
    write("docs/other.md", "Game")
    assert _report(workspace, "--fix")["files"] == []
    assert not (workspace / LEDGER).exists()


@pytest.mark.parametrize("config", ["[presets", "[presets]\ndocs=1", "[rules]\nexclude=false"])
def test_invalid_config_stops_repair(workspace: Path, write: Write, config: str) -> None:
    write(".devkit/config.toml", config)
    write("docs/other.md", "Game")
    result = CliRunner().invoke(cli, ["docs", "skeleton", "-w", str(workspace), "--fix", "--format", "json"])
    assert result.exit_code != 0
    assert json.loads(result.stdout)["error"]["code"] in {"CONFIG_INVALID", "RULES_CONFIG_INVALID"}
    assert not (workspace / ROOT).exists()
    assert not (workspace / LEDGER).exists()


def test_core_repair_checks_previous_layout_before_writing(workspace: Path, write: Write) -> None:
    write("docs/capabilities/game/CAP-game.md", "Game")
    write("docs/behavior/ux/menu.md", "Menu")
    result = CliRunner().invoke(cli, ["docs", "skeleton", "-w", str(workspace), "--fix", "--format", "json"])
    assert json.loads(result.stdout)["error"]["code"] == "CONFIG_INVALID"
    assert not (workspace / ROOT).exists()
    assert not (workspace / AREA).exists()
    assert not (workspace / LEDGER).exists()


def test_full_starter_comparison_survives_receipt_free_checkout(workspace: Path, write: Write) -> None:
    write(".devkit/config.toml", 'schema = 1\n[presets]\ndocs = ["core", "docs-skeleton"]\n')
    cli_runner = CliRunner()

    def sync() -> None:
        result = cli_runner.invoke(cli, ["sync", "-w", str(workspace)])
        assert result.exit_code == 0, (result.output, result.exception)

    sync()
    ledger = workspace / LEDGER
    known = ledger.read_bytes()
    assert json.loads(known) == {path: sha256(seed).hexdigest() for path, seed in seed_files().items()}
    (workspace / ROOT).write_text("던전 방랑자")
    before = _report(workspace)
    assert {"path": ROOT, "status": "customized"} in before["files"]
    (workspace / ".devkit/installation.json").unlink()
    assert _report(workspace) == before
    sync()
    assert _report(workspace) == before
    assert ledger.read_bytes() == known
    assert (workspace / ROOT).read_text() == "던전 방랑자"
