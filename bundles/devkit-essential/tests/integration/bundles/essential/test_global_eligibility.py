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
from devkit_dist.features.distribution.services.bundles import load_bundle
from devkit_dist.features.distribution.services.installation.discovery import InstalledBundle
from devkit_dist.features.distribution.services.installation.global_scope import ineligible_assets

PACKAGE = Path(__file__).resolve().parents[4]
BUNDLE = PACKAGE / "src/devkit_essential/bundles/essential/bundle"
SKILLS = ("orchestrate", "decision-brief", "code-sweep", "review-triage", "polish-skill", "retro", "product-review")
SUBAGENTS = ("role-worker", "scout", "reviewer", "implementer", "moonshot")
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
@pytest.mark.parametrize("presets", [["skills"], ["subagents"], ["subagents", "skills"]])
def test_global_scope_admits_the_essential_presets(presets: list[str]) -> None:
    assert ineligible_assets([_installed()], {"essential": presets}) == []


@pytest.mark.contract(GLOBAL_ELIGIBILITY)
def test_global_scope_admits_the_standalone_moonshot_skill_without_project_files() -> None:
    root = BUNDLE.parents[1] / "moonshot/bundle"
    bundle = load_bundle(root)
    installed = InstalledBundle("devkit-essential", bundle.version, bundle)
    assert ineligible_assets([installed], {"moonshot": ["core"]}) == []
    for path in (root / "skills/moonshot").rglob("*.md"):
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
