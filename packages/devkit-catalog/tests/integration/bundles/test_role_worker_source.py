"""Catalog delegation names the ``docs`` bundle as the source of ``role-worker`` (SPEC-generic-subagents AC-10).

``ADR-generic-subagents-in-docs-bundle`` moved ``role-worker`` from the devkit-dist ``devkit`` bundle to the
``docs`` bundle; catalog bundles declare no dependency and state the need in text only.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from distsupport.guidance import assert_rule

PACKAGE = Path(__file__).parents[3]
ORCHESTRATION = (
    "deep_research/bundle/skills/deep-research/references/orchestration.md",
    "design_explore/bundle/skills/design-explore/references/orchestration.md",
    "app_uiux_improve/bundle/skills/app-uiux-improve/references/orchestration.md",
)


@pytest.mark.parametrize("reference", ORCHESTRATION)
def test_the_stop_cause_names_a_deselected_docs_bundle(reference: str) -> None:
    text = (PACKAGE / "src/devkit_catalog" / reference).read_text()
    assert_rule(text, "`role-worker` is unavailable", "stop", "deselected `docs` bundle")
    assert "deselected `devkit` bundle" not in text


def test_the_readme_states_the_docs_bundle_need() -> None:
    readme = (PACKAGE / "README.md").read_text()
    assert_rule(readme, "skills that delegate", "`role-worker`", "`docs` bundle of devkit-docs")
    assert_rule(readme, "without that bundle", "stop the delegation", "deselected `docs` bundle")
