"""``OVERRIDE_ORPHANED``: every sync warns about recorded overrides of assets no installed bundle ships any longer
(SPEC-sync-orphan-override-notice), and ``override list`` marks the same records ``orphaned``
(SPEC-override-list-orphaned), including an override whose asset moved to another kind and path
(SPEC-dedup-feedback-fixes)."""

from __future__ import annotations

import json
from contextlib import contextmanager
from pathlib import Path

import pytest
from click.testing import CliRunner
from devkit.advisory import AdvisoryError
from devkit_dist.features.distribution.models.errors import PackageError, SelectionError
from devkit_dist.features.distribution.services.installation.config import update_config
from devkit_dist.features.distribution.services.installation.discovery import Discovered, InstalledBundle
from devkit_dist.features.distribution.services.installation.receipt import read_receipt
from devkit_dist.features.distribution.usecases import commands as operations
from devkit_dist.features.distribution.usecases.override_commands import (
    accept_override,
    create_override,
    diff_override,
    remove_override,
)
from devkit_dist.features.distribution.usecases.sync import sync_project
from devkit_dist.features.project.repositories.receipt import OVERRIDES_PATH
from distsupport.distribution import cli, instruction, reload, write_bundle

CODE = "OVERRIDE_ORPHANED"
GUIDE = '[[assets]]\nid = "guide"\nkind = "instruction"\nsource = "guide.md"\n'
HELPER = '[[assets]]\nid = "helper"\nkind = "instruction"\nsource = "subagents/helper.md"\n'
SNAP = '[[assets]]\nid = "snap"\nkind = "instruction"\nsource = "instructions/snap.md"\n'
SNAP_PLAYBOOK = '[[assets]]\nid = "snap"\nkind = "playbook"\nsource = "playbooks/snap.md"\n'


def _manifest(name: str, *assets: str) -> str:
    ids = ", ".join(f'"{block.split(chr(34))[1]}"' for block in assets)
    return f'schema = 1\nname = "{name}"\nversion = "0.1.0"\ndefault_preset = "core"\n{"".join(assets)}' + (
        f"[presets.core]\nassets = [{ids}]\n"
    )


def _bundle(tmp_path: Path, name: str, *assets: str) -> InstalledBundle:
    files = {"guide.md": instruction("guide"), "subagents/helper.md": instruction("helper")}
    return write_bundle(tmp_path / f"{name}-source", _manifest(name, *assets), files, package=name)


def _drop_helper(item: InstalledBundle) -> InstalledBundle:
    """The upgrade of ``item`` that no longer ships ``helper``."""
    (item.bundle.root / "bundle.toml").write_text(_manifest(item.bundle.name, GUIDE))
    return reload(item)


def _orphaned(notices: list[AdvisoryError]) -> list[AdvisoryError]:
    return [notice for notice in notices if notice.code == CODE]


@pytest.fixture
def project(tmp_path: Path) -> Path:
    root = tmp_path / "consumer"
    (root / ".devkit").mkdir(parents=True)
    return root


@pytest.fixture
def a(tmp_path: Path) -> InstalledBundle:
    return _bundle(tmp_path, "a", GUIDE, HELPER)


@pytest.fixture
def orphaned_project(project: Path, a: InstalledBundle) -> tuple[Path, list[InstalledBundle]]:
    """AC-01's project after its sync: ``a:helper`` overridden, then dropped by an upgrade of ``a``."""
    update_config(project, presets={"a": ["core"]}, agents=[])
    sync_project(project, [a])
    create_override(project, [a], "a:helper")
    upgraded = [_drop_helper(a)]
    sync_project(project, upgraded)
    return project, upgraded


def test_sync_warns_about_an_override_of_an_asset_its_bundle_dropped(project: Path, a: InstalledBundle) -> None:
    update_config(project, presets={"a": ["core"]}, agents=[])
    sync_project(project, [a])
    create_override(project, [a], "a:helper")
    upgraded = [_drop_helper(a)]

    (notice,) = _orphaned(sync_project(project, upgraded).notices)

    assert notice.level.name == "WARNING" and notice.exit_code == 0
    assert "a:helper" in notice.message
    assert notice.target_files == (f"{OVERRIDES_PATH}/a/subagents/helper.md",)
    assert notice.fix == "uv run devkit override list"
    assert notice.details == ("uv run devkit override remove a:helper",)
    receipt = read_receipt(project)
    assert receipt is not None and "helper" in receipt.overrides["a"]


def test_one_notice_names_every_orphan_including_an_uninstalled_bundle(
    tmp_path: Path, project: Path, a: InstalledBundle
) -> None:
    gone = _bundle(tmp_path, "gone", GUIDE)
    update_config(project, presets={"a": ["core"], "gone": ["core"]}, agents=[])
    sync_project(project, [a, gone])
    create_override(project, [a, gone], "a:helper")
    create_override(project, [a, gone], "gone:guide")
    update_config(project, deselect=["gone"])
    sync_project(project, [a, gone])

    # The upgrade drops ``a:helper``, and the package of ``gone`` is uninstalled.
    (notice,) = _orphaned(sync_project(project, [_drop_helper(a)]).notices)

    assert notice.message.endswith(": a:helper, gone:guide")
    assert notice.target_files == (f"{OVERRIDES_PATH}/a/subagents/helper.md", f"{OVERRIDES_PATH}/gone/guide.md")
    # ``override remove`` needs the bundle installed: only the installed one gets its command.
    assert notice.details == ("uv run devkit override remove a:helper",)


def test_overrides_that_apply_or_apply_again_are_not_orphaned(
    tmp_path: Path, project: Path, a: InstalledBundle
) -> None:
    parked = _bundle(tmp_path, "parked", GUIDE)
    update_config(project, presets={"a": ["core"], "parked": ["core"]}, agents=[])
    sync_project(project, [a, parked])
    create_override(project, [a, parked], "a:guide")
    create_override(project, [a, parked], "parked:guide")
    update_config(project, deselect=["parked"])

    result = sync_project(project, [a, parked])

    assert _orphaned(result.notices) == []
    receipt = read_receipt(project)
    assert receipt is not None and set(receipt.overrides) == {"a", "parked"}


@pytest.mark.parametrize(("dry_run", "locked"), [(True, False), (False, True)], ids=["dry-run", "locked"])
def test_dry_run_and_locked_syncs_warn_too(
    orphaned_project: tuple[Path, list[InstalledBundle]], dry_run: bool, locked: bool
) -> None:
    project, upgraded = orphaned_project

    (notice,) = _orphaned(sync_project(project, upgraded, dry_run=dry_run, locked=locked).notices)

    assert notice.target_files == (f"{OVERRIDES_PATH}/a/subagents/helper.md",)


def test_a_bundle_that_fails_to_load_is_not_reported(tmp_path: Path, project: Path, a: InstalledBundle) -> None:
    other = _bundle(tmp_path, "other", GUIDE)
    update_config(project, presets={"a": ["core"], "other": ["core"]}, agents=[])
    sync_project(project, [a, other])
    create_override(project, [a, other], "other:guide")
    update_config(project, deselect=["other"])
    sync_project(project, [a, other])

    # The package of ``other`` is still installed but its bundle no longer loads: its assets are unknown.
    unusable = Discovered([a], {"other": PackageError("other: installed bundle is invalid")})
    result = sync_project(project, unusable)

    assert _orphaned(result.notices) == []
    assert "BUNDLE_PACKAGE_INVALID" in [notice.code for notice in result.notices]


def test_removing_the_orphaned_override_ends_the_warning(orphaned_project: tuple[Path, list[InstalledBundle]]) -> None:
    project, upgraded = orphaned_project

    removed = remove_override(project, upgraded, "a:helper")

    assert _orphaned(removed.notices) == []
    assert _orphaned(sync_project(project, upgraded).notices) == []


def test_check_reports_the_warning_and_fails_only_under_strict(
    orphaned_project: tuple[Path, list[InstalledBundle]], monkeypatch: pytest.MonkeyPatch
) -> None:
    project, upgraded = orphaned_project

    @contextmanager
    def found():
        yield upgraded

    monkeypatch.setattr(operations, "discover_bundles", found)
    runner = CliRunner()

    check = runner.invoke(cli, ["sync", "--check", "-w", str(project)])
    assert check.exit_code == 0, check.output
    assert f"[WARN]   ({CODE})" in check.stderr
    assert "[ACTION] CONTINUE" in check.stderr
    assert "[FIX]    uv run devkit override list" in check.stderr

    strict = runner.invoke(cli, ["sync", "--check", "--strict", "-w", str(project)])
    assert strict.exit_code == 1, strict.output

    data = runner.invoke(cli, ["sync", "--check", "--format", "json", "-w", str(project)])
    assert data.exit_code == 0, data.output
    payload = json.loads(data.stdout)
    assert payload["errors"] == []
    (notice,) = [item for item in payload["notices"] if item["code"] == CODE]
    assert notice["level"] == "WARNING"
    assert notice["advisory"]["fix"] == "uv run devkit override list"


def _list(monkeypatch: pytest.MonkeyPatch, project: Path, installed: list[InstalledBundle]) -> dict[str, dict]:
    """``override list`` entries by ``<bundle>:<asset>``, with ``installed`` as the discovered bundles."""

    @contextmanager
    def found():
        yield installed

    monkeypatch.setattr(operations, "discover_bundles", found)
    result = CliRunner().invoke(cli, ["override", "list", "-w", str(project)])
    assert result.exit_code == 0, result.output
    return {f"{item['bundle']}:{item['asset']}": item for item in json.loads(result.stdout)["overrides"]}


def test_override_list_marks_an_override_of_an_asset_its_bundle_dropped(
    orphaned_project: tuple[Path, list[InstalledBundle]], monkeypatch: pytest.MonkeyPatch
) -> None:
    project, upgraded = orphaned_project

    entries = _list(monkeypatch, project, upgraded)

    assert entries == {
        "a:helper": {
            "bundle": "a",
            "asset": "helper",
            "kind": "instruction",
            "relative_path": "subagents/helper.md",
            "drift_detected": False,
            "orphaned": True,
        }
    }


def test_override_list_marks_exactly_the_overrides_the_warning_names(
    tmp_path: Path, project: Path, a: InstalledBundle, monkeypatch: pytest.MonkeyPatch
) -> None:
    gone = _bundle(tmp_path, "gone", GUIDE)
    parked = _bundle(tmp_path, "parked", GUIDE)
    broken = _bundle(tmp_path, "broken", GUIDE)
    everything = [a, gone, parked, broken]
    update_config(project, presets={name: ["core"] for name in ("a", "gone", "parked", "broken")}, agents=[])
    sync_project(project, everything)
    for selector in ("a:guide", "a:helper", "gone:guide", "parked:guide", "broken:guide"):
        create_override(project, everything, selector)
    update_config(project, deselect=["gone", "parked", "broken"])
    sync_project(project, everything)

    # ``a`` drops ``helper``, ``gone`` is uninstalled, ``parked`` is deselected and ``broken`` no longer loads.
    installed = Discovered([_drop_helper(a), parked], {"broken": PackageError("broken: installed bundle is invalid")})
    (notice,) = _orphaned(sync_project(project, installed).notices)
    entries = _list(monkeypatch, project, installed)

    assert {selector for selector, item in entries.items() if item["orphaned"]} == {"a:helper", "gone:guide"}
    assert notice.message.endswith(": a:helper, gone:guide")
    assert {selector: item["orphaned"] for selector, item in entries.items()} == {
        "a:guide": False,
        "a:helper": True,
        "broken:guide": False,
        "gone:guide": True,
        "parked:guide": False,
    }
    assert all(item["drift_detected"] is False for item in entries.values())


@pytest.fixture
def rekinded_project(tmp_path: Path, project: Path) -> tuple[Path, list[InstalledBundle]]:
    """AC-01's project before its sync: ``a:snap`` overridden as an instruction, then upgraded to a playbook at
    another path."""
    item = write_bundle(
        tmp_path / "a-source",
        _manifest("a", GUIDE, SNAP),
        {"guide.md": instruction("guide"), "instructions/snap.md": instruction("snap")},
        package="a",
    )
    update_config(project, presets={"a": ["core"]}, agents=[])
    sync_project(project, [item])
    create_override(project, [item], "a:snap")
    (item.bundle.root / "instructions/snap.md").unlink()
    (item.bundle.root / "playbooks").mkdir()
    (item.bundle.root / "playbooks/snap.md").write_text("---\nname: snap\ndescription: Take a snapshot.\n---\nSteps.\n")
    (item.bundle.root / "bundle.toml").write_text(_manifest("a", GUIDE, SNAP_PLAYBOOK))
    return project, [reload(item)]


def test_sync_warns_about_an_override_whose_asset_changed_kind_and_path(
    rekinded_project: tuple[Path, list[InstalledBundle]],
) -> None:
    project, upgraded = rekinded_project

    (notice,) = _orphaned(sync_project(project, upgraded).notices)

    assert notice.level.name == "WARNING" and notice.exit_code == 0
    assert notice.message.endswith(": a:snap (instruction instructions/snap.md is now playbook playbooks/snap.md)")
    assert notice.target_files == (f"{OVERRIDES_PATH}/a/instructions/snap.md",)
    assert notice.fix == "uv run devkit override list"
    assert notice.details == ("uv run devkit override remove a:snap",)
    receipt = read_receipt(project)
    assert receipt is not None and receipt.overrides["a"]["snap"].kind == "instruction"
    assert (project / f"{OVERRIDES_PATH}/a/instructions/snap.md").is_file()


def test_override_list_marks_an_override_whose_asset_changed_kind(
    rekinded_project: tuple[Path, list[InstalledBundle]], monkeypatch: pytest.MonkeyPatch
) -> None:
    project, upgraded = rekinded_project
    sync_project(project, upgraded)

    entries = _list(monkeypatch, project, upgraded)

    assert entries["a:snap"] == {
        "bundle": "a",
        "asset": "snap",
        "kind": "instruction",
        "relative_path": "instructions/snap.md",
        "drift_detected": False,
        "orphaned": True,
    }


def test_removing_the_override_of_a_rekinded_asset_ends_the_warning(
    rekinded_project: tuple[Path, list[InstalledBundle]],
) -> None:
    project, upgraded = rekinded_project
    sync_project(project, upgraded)
    # Like a removed asset's record, the moved one has nothing to diff or accept.
    for command in (diff_override, accept_override):
        with pytest.raises(SelectionError, match="no override found for a:snap"):
            command(project, upgraded, "a:snap")

    removed = remove_override(project, upgraded, "a:snap")

    assert removed.paths == [f"{OVERRIDES_PATH}/a/instructions/snap.md"]
    assert not (project / f"{OVERRIDES_PATH}/a/instructions/snap.md").exists()
    assert _orphaned(removed.notices) == []
    assert _orphaned(sync_project(project, upgraded).notices) == []
    receipt = read_receipt(project)
    assert receipt is not None and "snap" not in receipt.overrides.get("a", {})


def test_an_undeployed_override_at_the_assets_current_path_is_not_orphaned(
    rekinded_project: tuple[Path, list[InstalledBundle]],
) -> None:
    project, upgraded = rekinded_project
    update_config(project, deselect=["a"])
    # The project re-creates the override by hand at the playbook path while ``a`` is deselected.
    moved_to = project / f"{OVERRIDES_PATH}/a/playbooks/snap.md"
    moved_to.parent.mkdir(parents=True)
    moved_to.write_text("---\nname: snap\ndescription: Take a snapshot.\n---\nOur steps.\n")

    result = sync_project(project, upgraded)

    assert _orphaned(result.notices) == []
    receipt = read_receipt(project)
    assert receipt is not None
    record = receipt.overrides["a"]["snap"]
    assert (record.kind, record.relative_path) == ("playbook", "playbooks/snap.md")


@pytest.mark.parametrize("deployed", [True, False], ids=["deployed", "deselected"])
def test_a_kind_change_at_the_same_path_keeps_the_override_applying(
    tmp_path: Path, project: Path, deployed: bool
) -> None:
    same = '[[assets]]\nid = "snap"\nkind = "{kind}"\nsource = "snap.md"\n'
    item = write_bundle(
        tmp_path / "a-source",
        _manifest("a", GUIDE, same.format(kind="instruction")),
        {"guide.md": instruction("guide"), "snap.md": instruction("snap")},
        package="a",
    )
    update_config(project, presets={"a": ["core"]}, agents=[])
    sync_project(project, [item])
    create_override(project, [item], "a:snap")
    if not deployed:
        update_config(project, deselect=["a"])
    (item.bundle.root / "bundle.toml").write_text(_manifest("a", GUIDE, same.format(kind="playbook")))

    result = sync_project(project, [reload(item)])

    assert _orphaned(result.notices) == []
    receipt = read_receipt(project)
    assert receipt is not None
    record = receipt.overrides["a"]["snap"]
    assert (record.kind, record.relative_path) == ("playbook", "snap.md")
