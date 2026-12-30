"""The ``essential`` skills and generic subagents are eligible for global installation; their documents are unmarked.

The skills of ``essential:skills`` and the five subagents of ``essential:subagents`` declare
``global_eligible = true``, so ``devkit add --global`` admits both presets; the orchestration documents take no
key. The skills' conditional devkit mentions are checked by ``test_explicit_skills``; the subagent bodies name no
devkit path, command or project document at all.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest
import yaml
from devkit_dist.features.distribution.services.bundles import load_bundle
from devkit_dist.features.distribution.services.installation.discovery import InstalledBundle
from devkit_dist.features.distribution.services.installation.global_scope import ineligible_assets
from devkit_dist.features.distribution.usecases.global_sync import sync_global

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
DEVKIT_MENTION = re.compile(r"\.devkit/|`devkit |\bdevkit (sync|add|get-context|docs|rules)\b")
DOC_ID = re.compile(r"\b(ADR|PADR|CAP|UC|UX|ARCH|SPEC|PROP|MS|MAT|FB)-[A-Za-z0-9]")
GLOBAL_ELIGIBILITY = "CAP-DIST-global-scope#global-eligibility"


def _installed() -> InstalledBundle:
    bundle = load_bundle(BUNDLE)
    return InstalledBundle("devkit-essential", bundle.version, bundle)


@pytest.mark.contract(GLOBAL_ELIGIBILITY)
def test_exactly_the_skills_and_subagents_are_marked_global_eligible() -> None:
    bundle = _installed().bundle
    marked = {asset.id for asset in bundle.assets if asset.global_eligible}
    assert marked == {*SKILLS, *SUBAGENTS}
    for asset in bundle.assets:
        if asset.kind == "document":
            assert "global_eligible" not in _manifest_entry(asset.id)


@pytest.mark.contract(GLOBAL_ELIGIBILITY)
@pytest.mark.parametrize("presets", [["skills"], ["subagents"], ["subagents", "skills"], ["all"]])
def test_global_scope_admits_the_essential_presets(presets: list[str]) -> None:
    assert ineligible_assets([_installed()], {"essential": presets}) == []


@pytest.mark.contract(GLOBAL_ELIGIBILITY)
@pytest.mark.parametrize("preset", ["skills", "all"])
def test_global_sync_projects_all_skills_for_explicit_use(tmp_path: Path, preset: str) -> None:
    sync_global(tmp_path, [_installed()], agents=["codex"], presets={"essential": [preset]})
    for name in SKILLS:
        root = tmp_path / ".agents/skills" / name
        assert (root / "SKILL.md").is_file()
        policy = yaml.safe_load((root / "agents/openai.yaml").read_text())["policy"]
        assert policy["allow_implicit_invocation"] is False
    for skill in ("kit-skillify", "kit-docs-enrich"):
        for resource in (BUNDLE / "skills" / skill / "references").glob("*.md"):
            installed = tmp_path / ".agents/skills" / skill / "references" / resource.name
            assert installed.read_bytes() == resource.read_bytes()
    moonshot = tmp_path / ".agents/skills/kit-moonshot"
    stance = (moonshot / "orchestration.md").read_bytes()
    assert stance == (BUNDLE / "orchestration.md").read_bytes()
    for pattern in (BUNDLE / "orchestration").glob("*.md"):
        assert (moonshot / "orchestration" / pattern.name).read_bytes() == pattern.read_bytes()
    assert (tmp_path / ".codex/agents/moonshot-designer.toml").is_file() is (preset == "all")


@pytest.mark.contract(GLOBAL_ELIGIBILITY)
def test_the_moonshot_skill_needs_no_devkit_workspace() -> None:
    for path in (BUNDLE / "skills/kit-moonshot").rglob("*.md"):
        text = path.read_text()
        assert not DEVKIT_MENTION.search(text), path
        assert not DOC_ID.search(text), path


@pytest.mark.contract(GLOBAL_ELIGIBILITY)
@pytest.mark.parametrize("subagent", SUBAGENTS)
def test_each_subagent_body_needs_no_devkit_workspace(subagent: str) -> None:
    text = (BUNDLE / "subagents" / f"{subagent}.md").read_text()
    body = text.split("---\n", 2)[2]
    assert not DEVKIT_MENTION.search(body), subagent
    assert not DOC_ID.search(body), subagent


def _manifest_entry(asset_id: str) -> str:
    """The raw ``[[assets]]`` table of ``asset_id`` in ``bundle.toml``."""
    for entry in (BUNDLE / "bundle.toml").read_text().split("[[assets]]"):
        if f'id = "{asset_id}"' in entry:
            return entry.split("[presets.")[0]
    raise AssertionError(asset_id)
