"""One sync moves the generic subagents and the stance from the ``docs`` bundle to the ``essential`` bundle.

The pre-change ``docs`` bundle is rebuilt here: the current bundle plus the five subagents and an ``orchestration``
skill made from the stance, all in ``core``.
"""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest
from devkit_dist.features.distribution.services.bundles import load_bundle
from devkit_dist.features.distribution.services.installation.config import update_config
from devkit_dist.features.distribution.services.installation.discovery import InstalledBundle
from devkit_dist.features.distribution.services.installation.receipt import read_receipt
from devkit_dist.features.distribution.usecases.sync import sync_project

PACKAGE = Path(__file__).resolve().parents[4]
BUNDLE = PACKAGE / "src/devkit_essential/bundles/essential/bundle"
DOCS_BUNDLE = PACKAGE.parent / "devkit-docs/src/devkit_docs/bundles/docs/bundle"
HOSTS = ("claude-code", "codex", "antigravity")
SUBAGENTS = ("role-worker", "scout", "reviewer", "implementer", "moonshot")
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


def _pre_change_docs(root: Path) -> Path:
    """The ``docs`` bundle as it shipped before devkit-essential, built under ``root``."""
    shutil.copytree(DOCS_BUNDLE, root)
    shutil.copytree(BUNDLE / "subagents", root / "subagents")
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
        f'[[assets]]\nid = "{name}"\nkind = "subagent"\nsource = "subagents/{name}.md"\n\n' for name in SUBAGENTS
    )
    assets += '[[assets]]\nid = "orchestration"\nkind = "skill"\nsource = "skills/orchestration"\ncontext_prerequisite = false\n\n'
    listed = "".join(f'    "{name}",\n' for name in (*SUBAGENTS, "orchestration"))
    assert text.count("[presets.core]") == 1 and text.count('    "roles",\n]') == 1
    text = text.replace("[presets.core]", assets + "[presets.core]")
    manifest.write_text(text.replace('    "roles",\n]', '    "roles",\n' + listed + "]"))
    return root


@pytest.fixture(scope="module")
def upgraded(tmp_path_factory: pytest.TempPathFactory) -> tuple[Path, dict[str, bool]]:
    target = tmp_path_factory.mktemp("consumer")
    old_docs = load_bundle(_pre_change_docs(tmp_path_factory.mktemp("old") / "bundle"))
    update_config(target, presets={"docs": ["core"]}, agents=list(HOSTS))
    sync_project(target, [InstalledBundle("devkit-docs", "0.1.6", old_docs)])
    before = {path: (target / path).exists() for path in SUPERSEDED}
    sync_project(
        target,
        [
            InstalledBundle("devkit-docs", "0.1.7", load_bundle(DOCS_BUNDLE)),
            InstalledBundle("devkit-essential", "0.1.7", load_bundle(BUNDLE)),
        ],
    )
    return target, before


@pytest.mark.contract(RULE)
def test_the_pre_change_sync_deployed_the_superseded_copies(upgraded: tuple[Path, dict[str, bool]]) -> None:
    _, before = upgraded
    assert all(before.values()), before


@pytest.mark.contract(RULE)
@pytest.mark.parametrize("host", HOSTS)
def test_every_projected_subagent_stays_at_its_native_path(upgraded: tuple[Path, dict[str, bool]], host: str) -> None:
    target, _ = upgraded
    for name in SUBAGENTS:
        projected = target / PROJECTIONS[host].format(name)
        if host == "antigravity" and name == "moonshot":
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
