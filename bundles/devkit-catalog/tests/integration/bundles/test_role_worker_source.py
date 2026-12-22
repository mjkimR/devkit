"""Catalog delegation names the devkit-essential ``essential`` bundle as the source of ``role-worker``.

``ADR-essential-delegation-package`` moved ``role-worker`` from the ``docs`` bundle to the ``essential`` bundle of
devkit-essential, which devkit-catalog requires with an exact pin (SPEC-essential-package AC-11, AC-12).
"""

from __future__ import annotations

import re
import tomllib
from pathlib import Path

import pytest
from distsupport.guidance import assert_rule

PACKAGE = Path(__file__).parents[3]
ESSENTIAL = PACKAGE.parents[1] / "bundles/devkit-essential"
ROLE_WORKER = ESSENTIAL / "src/devkit_essential/bundles/essential/bundle/subagents/role-worker.md"
ORCHESTRATION = (
    "deep_research/bundle/skills/deep-research/references/orchestration.md",
    "deep_research/bundle/skills/discovery/references/orchestration.md",
    "design_explore/bundle/skills/design-explore/references/orchestration.md",
    "app_uiux_improve/bundle/skills/app-uiux-improve/references/orchestration.md",
)


def test_role_worker_ships_in_the_essential_bundle() -> None:
    assert ROLE_WORKER.is_file()


@pytest.mark.parametrize("reference", ORCHESTRATION)
def test_the_stop_cause_names_a_deselected_essential_bundle(reference: str) -> None:
    text = (PACKAGE / "src/devkit_catalog" / reference).read_text()
    assert_rule(
        text,
        "`role-worker` is unavailable",
        "stop that delegation",
        "deselected `essential` bundle",
        "without its `subagents` preset",
        "never spawn another subagent type",
    )
    assert "deselected `docs` bundle" not in text


def test_the_catalog_pins_the_essential_version_exactly() -> None:
    catalog = tomllib.loads((PACKAGE / "pyproject.toml").read_text())["project"]
    essential = tomllib.loads((ESSENTIAL / "pyproject.toml").read_text())["project"]
    requirements = [item for item in catalog["dependencies"] if item.startswith("devkit-essential")]
    assert requirements == [f"devkit-essential=={essential['version']}"]


def test_the_readme_states_the_essential_bundle_need() -> None:
    readme = (PACKAGE / "README.md").read_text()
    assert_rule(readme, "skills that delegate", "`role-worker`", "`essential` bundle of devkit-essential")
    assert_rule(readme, "without that bundle", "stop the delegation", "deselected `essential` bundle")


@pytest.mark.parametrize("reference", ORCHESTRATION)
def test_coordinators_route_only_relevant_essential_patterns(reference: str) -> None:
    text = (PACKAGE / "src/devkit_catalog" / reference).read_text()
    assert_rule(text, "method is undecided", "`.devkit/managed/essential/orchestration.md`")
    assert_rule(text, "each worker only its assignment", "pattern selection with the coordinator")
    patterns = set(re.findall(r"`\.devkit/managed/essential/orchestration/([a-z-]+\.md)`", text))
    expected = {
        "deep-research": {"parallel-lanes.md", "review-lenses.md"},
        "discovery": {"council.md"},
        "app-uiux-improve": {"builder-verifier.md"},
        "design-explore": {"council.md"},
    }
    assert patterns == expected[Path(reference).parents[1].name]
