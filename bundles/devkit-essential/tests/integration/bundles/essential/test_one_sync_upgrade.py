"""One sync upgrades earlier installations of the generic subagents and the brief-only designer.

The pre-change ``docs`` bundle is rebuilt here: the current bundle plus the five subagents and an ``orchestration``
skill made from the stance, all in ``core``.
"""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest
from devkit_dist.features.distribution.models.results import SyncResult
from devkit_dist.features.distribution.services.bundles import load_bundle
from devkit_dist.features.distribution.services.installation.config import update_config
from devkit_dist.features.distribution.services.installation.discovery import InstalledBundle
from devkit_dist.features.distribution.services.installation.receipt import read_receipt
from devkit_dist.features.distribution.usecases.sync import sync_project

PACKAGE = Path(__file__).resolve().parents[4]
BUNDLE = PACKAGE / "src/devkit_essential/bundles/essential/bundle"
DOCS_BUNDLE = PACKAGE.parents[1] / "packages/devkit-docs/src/devkit_docs/bundles/docs/bundle"
HOSTS = ("claude-code", "codex", "antigravity")
GENERIC = ("role-worker", "scout", "reviewer", "implementer")
OLD_SUBAGENTS = (*GENERIC, "moonshot")
SUBAGENTS = (*GENERIC, "moonshot-designer")
PROJECTIONS = {
    "claude-code": ".claude/agents/{}.md",
    "codex": ".codex/agents/{}.toml",
    "antigravity": ".agents/agents/{}.md",
}
SUPERSEDED = (
    ".devkit/managed/docs/subagents",
    ".devkit/managed/docs/skills/orchestration",
    ".claude/skills/orchestration",
    ".agents/skills/orchestration",
)
RULE = "CAP-DIST-essential-bundle#one-sync-upgrade"


def _write_old_designer(root: Path) -> None:
    old = root / "subagents/moonshot.md"
    old.parent.mkdir(parents=True, exist_ok=True)
    contract = (BUNDLE / "subagents/moonshot-designer.md").read_text()
    contract = contract.replace("role: moonshot-designer", "role: moonshot")
    contract = contract.replace("Moonshot Designer (brief-only)", "Moonshot (brief-only alternative designer)")
    old.write_text(contract.replace("# Moonshot Designer", "# Moonshot"))


def _pre_change_docs(root: Path) -> Path:
    """The ``docs`` bundle as it shipped before devkit-essential, built under ``root``."""
    shutil.copytree(DOCS_BUNDLE, root)
    _write_old_designer(root)
    for name in GENERIC:
        shutil.copy(BUNDLE / f"subagents/{name}.md", root / "subagents")
    skill = root / "skills/orchestration/SKILL.md"
    skill.parent.mkdir(parents=True)
    stance = (BUNDLE / "orchestration.md").read_text()
    skill.write_text(
        "---\nname: orchestration\ndescription: Run large or multi-part work as an orchestrator.\n---\n\n"
        + stance.replace("# Orchestration stance", "# Orchestration", 1)
    )
    manifest = root / "bundle.toml"
    text = manifest.read_text()
    assets = "".join(
        f'[[assets]]\nid = "{name}"\nkind = "subagent"\nsource = "subagents/{name}.md"\n\n' for name in OLD_SUBAGENTS
    )
    assets += '[[assets]]\nid = "orchestration"\nkind = "skill"\nsource = "skills/orchestration"\ncontext_prerequisite = false\n\n'
    listed = "".join(f'    "{name}",\n' for name in (*OLD_SUBAGENTS, "orchestration"))
    assert text.count("[presets.core]") == 1 and text.count('    "roles",\n]') == 1
    text = text.replace("[presets.core]", assets + "[presets.core]")
    manifest.write_text(text.replace('    "roles",\n]', '    "roles",\n' + listed + "]"))
    return root


def _pre_change_install(target: Path, old: Path) -> list[InstalledBundle]:
    """Sync ``target`` with the pre-change ``docs`` bundle built under ``old``; return that installation."""
    installed = [InstalledBundle("devkit-docs", "0.1.6", load_bundle(_pre_change_docs(old)))]
    update_config(target, presets={"docs": ["core"]}, agents=list(HOSTS))
    sync_project(target, installed)
    return installed


def _upgrade(target: Path) -> SyncResult:
    return sync_project(
        target,
        [
            InstalledBundle("devkit-docs", "0.1.7", load_bundle(DOCS_BUNDLE)),
            InstalledBundle("devkit-essential", "0.1.7", load_bundle(BUNDLE)),
        ],
    )


@pytest.fixture(scope="module")
def upgraded(tmp_path_factory: pytest.TempPathFactory) -> tuple[Path, dict[str, bool]]:
    target = tmp_path_factory.mktemp("consumer")
    _pre_change_install(target, tmp_path_factory.mktemp("old") / "bundle")
    before = {path: (target / path).exists() for path in SUPERSEDED}
    _upgrade(target)
    return target, before


@pytest.mark.contract(RULE)
def test_the_pre_change_sync_deployed_the_superseded_copies(upgraded: tuple[Path, dict[str, bool]]) -> None:
    _, before = upgraded
    assert all(before.values()), before


@pytest.mark.contract(RULE)
@pytest.mark.parametrize("host", HOSTS)
def test_projected_subagents_use_their_current_paths(upgraded: tuple[Path, dict[str, bool]], host: str) -> None:
    target, _ = upgraded
    assert not (target / PROJECTIONS[host].format("moonshot")).exists()
    for name in SUBAGENTS:
        projected = target / PROJECTIONS[host].format(name)
        if host == "antigravity" and name == "moonshot-designer":
            assert not projected.exists()
            continue
        assert projected.is_file(), (host, name)
        assert f".devkit/managed/essential/subagents/{name}.md" in projected.read_text(), (host, name)


@pytest.mark.contract(RULE)
def test_the_superseded_copies_are_removed_and_essential_owns_the_subagents(
    upgraded: tuple[Path, dict[str, bool]],
) -> None:
    target, _ = upgraded
    for path in SUPERSEDED:
        assert not (target / path).exists(), path
    assert (target / ".devkit/managed/essential/orchestration.md").is_file()
    receipt = read_receipt(target)
    assert receipt is not None
    assert {a.id for a in receipt.assets("subagent") if a.bundle == "essential"} == set(SUBAGENTS)
    assert not [a for a in receipt.assets("subagent") if a.bundle == "docs"]
    assert not [a for a in receipt.assets("skill") if a.id == "orchestration"]


@pytest.mark.contract(RULE)
def test_one_sync_replaces_the_old_essential_designer_and_its_projections(tmp_path: Path) -> None:
    old = tmp_path / "old/bundle"
    _write_old_designer(old)
    (old / "bundle.toml").write_text(
        """schema = 1
name = "essential"
version = "0.3.0"
default_preset = "subagents"
auto_select = true

[[assets]]
id = "moonshot"
kind = "subagent"
source = "subagents/moonshot.md"
global_eligible = true

[presets.subagents]
assets = ["moonshot"]
"""
    )
    target = tmp_path / "consumer"
    target.mkdir()
    update_config(target, agents=list(HOSTS))
    sync_project(target, [InstalledBundle("devkit-essential", "0.3.0", load_bundle(old))])
    managed = target / ".devkit/managed/essential/subagents"
    assert (managed / "moonshot.md").is_file()
    for host in ("claude-code", "codex"):
        assert (target / PROJECTIONS[host].format("moonshot")).is_file()

    bundle = load_bundle(BUNDLE)
    update_config(target, presets={"essential": ["all"]})
    sync_project(target, [InstalledBundle("devkit-essential", bundle.version, bundle)])
    assert not (managed / "moonshot.md").exists()
    assert (managed / "moonshot-designer.md").is_file()
    for host in ("claude-code", "codex"):
        assert not (target / PROJECTIONS[host].format("moonshot")).exists()
        projected = target / PROJECTIONS[host].format("moonshot-designer")
        assert ".devkit/managed/essential/subagents/moonshot-designer.md" in projected.read_text()
    assert (target / ".agents/skills/kit-moonshot/SKILL.md").is_file()


@pytest.mark.contract(RULE)
def test_a_hand_modified_superseded_copy_stays_with_an_orphan_left_notice(tmp_path: Path) -> None:
    target = tmp_path / "consumer"
    target.mkdir()
    _pre_change_install(target, tmp_path / "old/bundle")
    modified = target / ".devkit/managed/docs/subagents/scout.md"
    modified.write_text(modified.read_text() + "\nLocal edit.\n")
    result = _upgrade(target)
    assert modified.read_text().endswith("\nLocal edit.\n")
    left = [str(n) for n in result.notices if n.code == "ORPHAN_LEFT"]
    assert any(".devkit/managed/docs/subagents/scout.md" in notice for notice in left), left
    # The unmodified siblings are still removed, and essential owns the projection.
    assert not (target / ".devkit/managed/docs/subagents/reviewer.md").exists()
    assert not (target / ".devkit/managed/docs/skills/orchestration").exists()
    assert ".devkit/managed/essential/subagents/scout.md" in (target / ".claude/agents/scout.md").read_text()


@pytest.mark.contract(RULE)
def test_an_old_path_override_no_longer_applies_and_is_reported_orphaned(tmp_path: Path) -> None:
    target = tmp_path / "consumer"
    target.mkdir()
    installed = _pre_change_install(target, tmp_path / "old/bundle")
    override = target / ".devkit/overrides/docs/subagents/scout.md"
    override.parent.mkdir(parents=True)
    marker = "Old-path override line."
    override.write_text((BUNDLE / "subagents/scout.md").read_text().replace("# Scout\n", f"# Scout\n\n{marker}\n", 1))
    sync_project(target, installed)
    assert marker in (target / ".claude/agents/scout.md").read_text()
    result = _upgrade(target)
    orphaned = [str(n) for n in result.notices if n.code == "OVERRIDE_ORPHANED"]
    assert any("docs:scout" in notice for notice in orphaned), orphaned
    assert override.is_file()
    for host in HOSTS:
        assert marker not in (target / PROJECTIONS[host].format("scout")).read_text(), host
    assert marker not in (target / ".devkit/managed/essential/subagents/scout.md").read_text()
