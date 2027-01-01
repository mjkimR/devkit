"""The built-in ``harness`` bundle of devkit-agt: the harness and ``devkit run`` guidance that left ``devkit``.

It is auto-selected and built in wherever devkit-agt is installed (``ADR-dist-bundles-compatibility``).
"""

from __future__ import annotations

import json
import re
import shutil
import tomllib
from importlib import resources
from pathlib import Path

import pytest
from click.testing import CliRunner
from devkit_dist.cli import cli
from devkit_dist.features.distribution.services.bundles import load_bundle
from devkit_dist.features.distribution.services.installation.config import update_config
from devkit_dist.features.distribution.services.installation.discovery import InstalledBundle, discover_bundles
from devkit_dist.features.distribution.usecases.context import GetContext
from devkit_dist.features.distribution.usecases.override_commands import create_override
from devkit_dist.features.distribution.usecases.sync import sync_project
from distsupport.guidance import assert_rule

PACKAGE = Path(__file__).parents[4]
BUNDLE = PACKAGE / "src/devkit_agt/bundles/harness/bundle"
INSTRUCTIONS = ["devkit-run", "harness-assets", "harness-consumption"]


def _devkit_root() -> Path:
    path = resources.files("devkit_dist.bundles.devkit").joinpath("bundle")
    assert isinstance(path, Path)
    return path


@pytest.mark.contract("CAP-HARN-shared-code#opt-in-preset")
def test_the_bundle_is_auto_selected_with_its_core_preset() -> None:
    bundle = load_bundle(BUNDLE)
    assert (bundle.name, bundle.default_preset, bundle.auto_select) == ("harness", "core", True)
    assert bundle.preset_names == ["all", "core", "run", "shared-code"]
    assert bundle.select(["core"]) == set(INSTRUCTIONS)
    assert bundle.select(["run"]) == {"devkit-run", "run-pointer"}
    assert bundle.select(["shared-code"]) == {"shared-marker", "function-copy"}  # opt-in: never part of core
    kinds = {asset.id: asset.kind for asset in bundle.assets}
    assert {kinds[asset] for asset in bundle.select(["core"])} == {"instruction"}  # nothing in AGENTS.md by default
    assert kinds["run-pointer"] == "guidance"
    assert bundle.version == tomllib.loads((BUNDLE / "bundle.toml").read_text())["version"]


def test_the_constitution_holds_the_harness_contracts() -> None:
    constitution = (BUNDLE / "AGENTS.md").read_text("utf-8")
    assert_rule(constitution, "`[rules]`", "`[gates]`", "`.devkit/config.toml`")
    assert_rule(constitution, "`devkit rules check --staged`", "`--ci`", "only", "`.devkit/installation.json`")
    assert_rule(constitution, "commit", "receipt", "every change")
    assert len(constitution.splitlines()) <= 100


def test_harness_keeps_its_own_facts_when_the_devkit_bundle_is_removed() -> None:
    # The devkit bundle can be removed, so each harness instruction keeps the one fact it needs and points to the
    # devkit bundle only for the longer setup.
    consumption = (BUNDLE / "instructions/harness-consumption.md").read_text("utf-8")
    assert_rule(consumption, "`uv run devkit config template --print`", "defaults")
    assets = (BUNDLE / "instructions/harness-assets.md").read_text("utf-8")
    assert_rule(assets, "depends on `devkit-agt`, not", "`devkit-dist`", "`in-repo-bundle` instruction has the setup")


def test_discovery_reports_both_wheels_bundles_as_built_in() -> None:
    with discover_bundles() as installed:
        builtin = {item.bundle.name: item.package for item in installed if item.builtin}
        harness = next(item for item in installed if item.bundle.name == "harness")
    assert builtin == {
        "advisory": "devkit-dist",
        "authoring": "devkit-agt",
        "devkit": "devkit-dist",
        "context-reminder": "devkit-dist",
        "git-commits": "devkit-dist",
        "harness": "devkit-agt",
    }
    assert harness.auto_selected and harness.bundle.default_preset == "core"


@pytest.mark.contract("CAP-DIST-sync-and-transactions#defaults")
def test_a_fresh_sync_deploys_harness_without_an_auto_selected_notice(tmp_path: Path) -> None:
    result = CliRunner().invoke(cli, ["sync", "-w", str(tmp_path), "--format", "json"])
    assert result.exit_code == 0, result.output
    payload = json.loads(result.stdout)
    receipt = json.loads((tmp_path / ".devkit/installation.json").read_text())
    assert receipt["selection"]["presets"]["harness"] == ["core"]
    assert receipt["tool"]["package"] == "devkit-dist"
    packages = {record["bundle"]: record["package"] for record in receipt["packages"]}
    assert packages["harness"] == "devkit-agt" and packages["devkit"] == "devkit-dist"
    notices = [notice for notice in payload["notices"] if notice["code"] == "BUNDLE_AUTO_SELECTED"]
    assert not any("harness" in notice["message"] for notice in notices)
    assert all(notice["code"] != "HARNESS_ENGINE_MISSING" for notice in payload["notices"])
    listed = json.loads(CliRunner().invoke(cli, ["status", "--bundles", "-w", str(tmp_path)]).stdout)["installed"]
    entry = next(item for item in listed if item["bundle"] == "harness")
    assert (entry["package"], entry["builtin"], entry["auto_select"], entry["default_preset"]) == (
        "devkit-agt",
        True,
        True,
        "core",
    )


def test_the_run_preset_adds_one_agents_md_line_pointing_at_devkit_run(tmp_path: Path) -> None:
    target = tmp_path / "consumer"
    target.mkdir()
    update_config(target, presets={"harness": ["run"]}, agents=[])
    sync_project(target, [InstalledBundle("devkit-agt", "0.1.0", load_bundle(BUNDLE))])
    assert (target / ".devkit/managed/harness/instructions/devkit-run.md").is_file()
    block = (target / "AGENTS.md").read_text()
    [line] = [line for line in block.splitlines() if "devkit run" in line]
    assert_rule(line, "tests", "linters", "type checks", "`uv run devkit run -- <command>`")
    assert_rule(line, "read", "`.devkit/managed/harness/instructions/devkit-run.md`", "before")


def test_the_context_delivers_the_moved_guidance(tmp_path: Path) -> None:
    target = tmp_path / "consumer"
    target.mkdir()
    update_config(target, presets={"harness": ["core"]}, agents=[])
    sync_project(target, [InstalledBundle("devkit-agt", "0.1.0", load_bundle(BUNDLE))])
    context = GetContext().execute(target, "harness").to_dict()
    assert_rule(context["constitution"], "`[rules]`", "`[gates]`")
    headers = {entry["header"].split("\n", 1)[0] for entry in context["instructions"]}
    assert headers == {f"name: {name}" for name in INSTRUCTIONS}
    bodies = "\n".join(Path(entry["path"]).read_text() for entry in context["instructions"])
    for moved in (
        "devkit workflow next",
        "devkit rules check --staged",
        "git rev-parse --path-format=absolute --git-common-dir",
        "<common-git-dir>/devkit.config",
        "--rules-dir",
    ):
        assert moved in bodies
    for entry in context["instructions"]:
        assert "description: Read before" in entry["header"] and entry["header"].isascii()


def test_an_override_of_a_moved_asset_stops_applying_and_is_recreated_in_harness(tmp_path: Path) -> None:
    # The devkit bundle as it was before the split: devkit-run lived in it.
    old = tmp_path / "old-devkit"
    shutil.copytree(_devkit_root(), old)
    shutil.copy(BUNDLE / "instructions/devkit-run.md", old / "instructions/devkit-run.md")
    manifest = old / "bundle.toml"
    # Append devkit-run to whatever the core preset lists now, so a later devkit asset does not break the fixture.
    text, count = re.subn(
        r"(\[presets\.core\]\nassets = \[[^\]]*)\]", r'\1, "devkit-run"]', manifest.read_text(), count=1
    )
    assert count == 1
    manifest.write_text(
        text + '\n[[assets]]\nid = "devkit-run"\nkind = "instruction"\nsource = "instructions/devkit-run.md"\n'
    )
    target = tmp_path / "consumer"
    target.mkdir()
    update_config(target, presets={"devkit": ["core"]}, agents=[])
    before = [InstalledBundle("devkit-agt", "0.1.1", load_bundle(old))]
    sync_project(target, before)
    create_override(target, before, "devkit:devkit-run")
    override = target / ".devkit/overrides/devkit/instructions/devkit-run.md"
    override.write_text(override.read_text() + "\nProject note.\n")
    sync_project(target, before)

    after = [
        InstalledBundle("devkit-dist", "0.1.1", load_bundle(_devkit_root())),
        InstalledBundle("devkit-agt", "0.1.1", load_bundle(BUNDLE)),
    ]
    update_config(target, presets={"devkit": ["core"], "harness": ["core"]})
    sync_project(target, after)
    managed = target / ".devkit/managed/harness/instructions/devkit-run.md"
    assert managed.read_bytes() == (BUNDLE / "instructions/devkit-run.md").read_bytes()  # upstream, not the override
    assert "Project note." in override.read_text()  # the project's file is left in place
    assert not (target / ".devkit/managed/devkit/instructions/devkit-run.md").exists()
    create_override(target, after, "harness:devkit-run")
    assert (target / ".devkit/overrides/harness/instructions/devkit-run.md").is_file()
