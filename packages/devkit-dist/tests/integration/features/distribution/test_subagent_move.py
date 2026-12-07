"""A subagent that moves from one selected bundle to another in a single sync (SPEC-generic-subagents AC-08).

``ADR-generic-subagents-in-docs-bundle`` moves subagents between bundles in one release; exact package pins make
both owners change together, so one sync sees the old owner without the asset and the new owner with it.
"""

from __future__ import annotations

from pathlib import Path

from devkit_dist.features.distribution.services.installation.config import update_config
from devkit_dist.features.distribution.services.installation.discovery import InstalledBundle
from devkit_dist.features.distribution.services.installation.receipt import read_receipt
from devkit_dist.features.distribution.usecases.override_commands import create_override, list_overrides
from devkit_dist.features.distribution.usecases.sync import sync_project
from devkit_dist.features.project.repositories.receipt import MANAGED_PATH, OVERRIDES_PATH
from distsupport.distribution import instruction, reload, write_bundle

HELPER = """---
role: helper
title: Helper
description: Helps.
hosts:
  claude-code:
    status: native
    tools: [Read]
  codex:
    status: emulated
  antigravity:
    status: native
    tools: [view_file]
---

# Helper

Help with one assignment.
"""
GUIDE = '[[assets]]\nid = "guide"\nkind = "instruction"\nsource = "guide.md"\n'
HELPER_ASSET = '[[assets]]\nid = "helper"\nkind = "subagent"\nsource = "subagents/helper.md"\n'
PROJECTIONS = (".claude/agents/helper.md", ".codex/agents/helper.toml", ".agents/agents/helper.md")


def _manifest(name: str, *assets: str) -> str:
    ids = [block.split('"')[1] for block in assets]
    preset = ", ".join(f'"{asset_id}"' for asset_id in ids)
    return (
        f'schema = 1\nname = "{name}"\nversion = "0.1.0"\ndefault_preset = "core"\n'
        + "".join(assets)
        + f"[presets.core]\nassets = [{preset}]\n"
    )


def _bundles(tmp_path: Path) -> tuple[InstalledBundle, InstalledBundle]:
    files = {"guide.md": instruction("guide"), "subagents/helper.md": HELPER}
    old = write_bundle(tmp_path / "a", _manifest("a", GUIDE, HELPER_ASSET), files, package="pa")
    new = write_bundle(tmp_path / "b", _manifest("b", GUIDE), {"guide.md": instruction("guide")}, package="pb")
    return old, new


def test_a_subagent_moves_between_bundles_in_one_sync(tmp_path: Path) -> None:
    old, new = _bundles(tmp_path)
    target = tmp_path / "consumer"
    target.mkdir()
    update_config(target, presets={"a": ["core"], "b": ["core"]}, agents=["claude-code", "codex", "antigravity"])
    sync_project(target, [old, new])
    assert (target / f"{MANAGED_PATH}/a/subagents/helper.md").is_file()
    create_override(target, [old, new], "a:helper")
    assert (target / f"{OVERRIDES_PATH}/a/subagents/helper.md").is_file()

    # The upgrade: bundle a drops the subagent and bundle b ships it.
    (tmp_path / "a/bundle.toml").write_text(_manifest("a", GUIDE))
    (tmp_path / "b/subagents").mkdir()
    (tmp_path / "b/subagents/helper.md").write_text(HELPER)
    (tmp_path / "b/bundle.toml").write_text(_manifest("b", GUIDE, HELPER_ASSET))
    moved = [reload(old), reload(new)]
    result = sync_project(target, moved)

    assert not (target / f"{MANAGED_PATH}/a/subagents/helper.md").exists()
    assert (target / f"{MANAGED_PATH}/b/subagents/helper.md").is_file()
    for projection in PROJECTIONS:
        assert f"`{MANAGED_PATH}/b/subagents/helper.md`" in (target / projection).read_text(), projection
    receipt = read_receipt(target)
    assert receipt is not None
    assert [(asset.bundle, asset.id) for asset in receipt.assets("subagent")] == [("b", "helper")]
    # The override of the removed asset stays recorded and listed, and the sync warns that it no longer applies, so
    # the project can move or drop it.
    listed = {(entry.bundle, entry.asset) for entry in list_overrides(target, moved)}
    assert ("a", "helper") in listed
    (orphaned,) = [notice for notice in result.notices if notice.code == "OVERRIDE_ORPHANED"]
    assert orphaned.target_files == (f"{OVERRIDES_PATH}/a/subagents/helper.md",)
    assert orphaned.fix == "uv run devkit override list"
