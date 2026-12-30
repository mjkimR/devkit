"""The ``essential`` bundle's opt-in ``skills`` preset: user-only skills that need no context load.

Selecting ``subagents`` and ``skills`` projects the skills beside the generic subagents; selecting only ``skills``
keeps the skills and deploys no subagent; the default selection projects no skill.
"""

from __future__ import annotations

import re
import shutil
from pathlib import Path

import pytest
import yaml
from devkit_dist.features.distribution.services.bundles import load_bundle
from devkit_dist.features.distribution.services.installation.config import update_config
from devkit_dist.features.distribution.services.installation.discovery import InstalledBundle
from devkit_dist.features.distribution.services.installation.receipt import read_receipt
from devkit_dist.features.distribution.usecases.sync import sync_project

PACKAGE = Path(__file__).resolve().parents[4]
BUNDLE = PACKAGE / "src/devkit_essential/bundles/essential/bundle"
SKILLS = (
    "kit-orchestrate",
    "kit-moonshot",
    "kit-decision-brief",
    "kit-code-sweep",
    "kit-review-triage",
    "kit-polish-skill",
    "kit-retro",
    "kit-product-review",
    "kit-skillify",
    "kit-knowledge",
    "kit-docs-enrich",
)
SUBAGENTS = ("role-worker", "scout", "reviewer", "implementer", "moonshot-designer")
HOSTS = ("claude-code", "codex", "antigravity")
# Codex and Antigravity share `.agents/skills`; Codex reads the user-only setting from `agents/openai.yaml` there.
SKILL_ROOTS = {"claude-code": ".claude/skills", "codex": ".agents/skills", "antigravity": ".agents/skills"}
SUBAGENT_PATHS = {
    "claude-code": ".claude/agents/{}.md",
    "codex": ".codex/agents/{}.toml",
    "antigravity": ".agents/agents/{}.md",
}
SKILLS_PRESET = "CAP-DIST-essential-bundle#skills-preset"


def _sync(target: Path, host: str, presets: dict[str, list[str]] | None = None) -> Path:
    bundle = load_bundle(BUNDLE)
    if presets is None:
        update_config(target, agents=[host])
    else:
        update_config(target, presets=presets, agents=[host])
    sync_project(target, [InstalledBundle("devkit-essential", bundle.version, bundle)])
    return target


def _frontmatter(data: str) -> dict[str, object]:
    return yaml.safe_load(data.split("---\n", 2)[1])


def _assert_user_only_skills(target: Path, host: str) -> None:
    root = target / SKILL_ROOTS[host]
    for name in SKILLS:
        source = (BUNDLE / f"skills/{name}/SKILL.md").read_text()
        projected = (root / name / "SKILL.md").read_text()
        metadata = _frontmatter(projected)
        assert metadata["name"] == name
        assert set(re.findall(r"[/$]([\w-]+)", str(metadata["description"]))) == {name}
        assert "DEVKIT:CONTEXT" not in projected, (host, name)
        if host == "claude-code":
            assert _frontmatter(projected)["disable-model-invocation"] is True, name
            assert projected.split("---\n", 2)[2] == source.split("---\n", 2)[2], name
        else:
            assert projected == source, (host, name)
            policy = yaml.safe_load((root / name / "agents/openai.yaml").read_text())["policy"]
            assert policy["allow_implicit_invocation"] is False, (host, name)

    assert (root / "kit-moonshot/references/core.md").read_bytes() == (BUNDLE / "moonshot.md").read_bytes(), host
    assert (root / "kit-moonshot/orchestration.md").read_bytes() == (BUNDLE / "orchestration.md").read_bytes(), host
    for pattern in (BUNDLE / "orchestration").glob("*.md"):
        for skill in ("kit-orchestrate", "kit-moonshot"):
            installed = root / skill / "orchestration" / pattern.name
            assert installed.read_bytes() == pattern.read_bytes(), (host, skill, pattern.name)

    for name in ("kit-product-review", "kit-skillify", "kit-docs-enrich"):
        skill = BUNDLE / "skills" / name
        for resource in skill.rglob("*.md"):
            if resource.name != "SKILL.md":
                installed = root / name / resource.relative_to(skill)
                assert installed.read_bytes() == resource.read_bytes(), (host, resource)


def _projected_subagents(target: Path, host: str) -> list[str]:
    return [name for name in SUBAGENTS if (target / SUBAGENT_PATHS[host].format(name)).exists()]


@pytest.mark.contract(SKILLS_PRESET)
def test_the_skills_preset_declares_user_only_skills_without_a_context_prerequisite() -> None:
    bundle = load_bundle(BUNDLE)
    assert set(bundle.presets["skills"]) == set(SKILLS)
    assets = {asset.id: asset for asset in bundle.assets if asset.id in SKILLS}
    assert set(assets) == set(SKILLS)
    for name, asset in assets.items():
        assert asset.kind == "skill", name
        assert asset.invocation == "user", name
        assert asset.context_prerequisite is False, name


@pytest.mark.contract(SKILLS_PRESET)
def test_the_default_preset_selects_no_skill() -> None:
    bundle = load_bundle(BUNDLE)
    assert bundle.default_preset == "subagents"
    assert not bundle.select([bundle.default_preset]) & set(SKILLS)


@pytest.mark.contract(SKILLS_PRESET)
@pytest.mark.parametrize("host", HOSTS)
def test_the_default_selection_projects_no_essential_skill(tmp_path: Path, host: str) -> None:
    target = _sync(tmp_path, host)
    receipt = read_receipt(target)
    assert receipt is not None
    assert not [a for a in receipt.assets("skill") if a.bundle == "essential"]
    assert not (target / ".devkit/managed/essential/skills").exists()
    for name in SKILLS:
        assert not (target / SKILL_ROOTS[host] / name).exists(), (host, name)


@pytest.mark.contract(SKILLS_PRESET)
@pytest.mark.parametrize("host", HOSTS)
def test_both_presets_then_skills_alone_keep_the_skills_and_drop_the_subagents(tmp_path: Path, host: str) -> None:
    target = _sync(tmp_path, host, {"essential": ["subagents", "skills"]})
    _assert_user_only_skills(target, host)
    assert _projected_subagents(target, host)
    assert (target / ".devkit/managed/essential/orchestration.md").is_file()
    assert (target / ".devkit/managed/essential/moonshot.md").is_file()

    _sync(target, host, {"essential": ["skills"]})
    _assert_user_only_skills(target, host)
    assert _projected_subagents(target, host) == [], host
    assert not (target / ".devkit/managed/essential/subagents").exists()
    assert not (target / ".devkit/managed/essential/orchestration").exists()
    assert not (target / ".devkit/managed/essential/moonshot.md").exists()
    receipt = read_receipt(target)
    assert receipt is not None
    assert not [a for a in receipt.assets("subagent") if a.bundle == "essential"]
    assert {a.id for a in receipt.assets("skill") if a.bundle == "essential"} == set(SKILLS)


@pytest.mark.contract(SKILLS_PRESET)
@pytest.mark.parametrize("host", HOSTS)
def test_deselecting_skills_removes_enrichment_and_its_lookup_guide(tmp_path: Path, host: str) -> None:
    target = _sync(tmp_path, host, {"essential": ["skills"]})
    skill = target / SKILL_ROOTS[host] / "kit-docs-enrich"
    router = skill / "SKILL.md"
    guide = skill / "references/devkit.md"
    assert "references/devkit.md" in router.read_text()
    assert guide.is_file()
    assert not _projected_subagents(target, host)

    _sync(target, host, {"essential": ["subagents"]})
    assert not router.exists()
    assert not guide.exists()
    expected = set(SUBAGENTS) - ({"moonshot-designer"} if host == "antigravity" else set())
    assert set(_projected_subagents(target, host)) == expected
    receipt = read_receipt(target)
    assert receipt is not None
    assert {a.id for a in receipt.assets("subagent") if a.bundle == "essential"} == set(SUBAGENTS)
    assert not [a for a in receipt.assets("skill") if a.bundle == "essential"]


@pytest.mark.contract(SKILLS_PRESET)
@pytest.mark.parametrize("host", HOSTS)
def test_sync_replaces_unprefixed_skills(tmp_path: Path, host: str) -> None:
    previous = tmp_path / "previous"
    shutil.copytree(BUNDLE, previous)
    manifest = previous / "bundle.toml"
    manifest.write_text(manifest.read_text().replace("kit-", ""))
    for name in SKILLS:
        old = name.removeprefix("kit-")
        folder = (previous / "skills" / name).rename(previous / "skills" / old)
        router = folder / "SKILL.md"
        router.write_text(router.read_text().replace(name, old))

    target = tmp_path / "project"
    target.mkdir()
    presets = {"essential": ["skills"]}
    update_config(target, presets=presets, agents=[host])
    bundle = load_bundle(previous)
    sync_project(target, [InstalledBundle("devkit-essential", bundle.version, bundle)])
    root = target / SKILL_ROOTS[host]
    old_paths = [root / name.removeprefix("kit-") / "SKILL.md" for name in SKILLS]
    assert all(path.is_file() for path in old_paths)

    _sync(target, host, presets)
    _assert_user_only_skills(target, host)
    assert not any(path.exists() for path in old_paths)
