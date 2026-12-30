"""The product review method works alone and can use independently gathered evidence and alternatives."""

from __future__ import annotations

from pathlib import Path

import pytest
from distsupport.guidance import assert_rule

PACKAGE = Path(__file__).resolve().parents[4]
SKILL = PACKAGE / "src/devkit_essential/bundles/essential/bundle/skills/kit-product-review"


@pytest.mark.contract("CAP-DIST-essential-bundle#product-review")
def test_solo_review_routes_the_decision_without_granting_authority() -> None:
    router = (SKILL / "SKILL.md").read_text()
    assert_rule(router, "no delegation or implementation authority")
    assert_rule(router, "work solo", "evidence", "idea generation")
    routes = {"discover": "2", "rethink": "2-6", "expand": "3-6", "validate": "4", "simplify": "5-6", "full": "2-7"}
    router = router.replace("\N{EN DASH}", "-")
    for mode, phases in routes.items():
        assert_rule(router, f"| {mode} | {phases} |")


@pytest.mark.contract("CAP-DIST-essential-bundle#product-review")
def test_integration_reuses_the_inventory_and_limits_discovery_to_missing_evidence() -> None:
    routing = (SKILL / "SKILL.md").read_text().replace("\N{EN DASH}", "-")
    assert_rule(routing, "several additions", "phases 5-6", "`validate`", "custom route")
    assert_rule(routing, "before phase 5", "any route", "reuse", "inventory")
    assert_rule(routing, "missing evidence", "change the comparison", "only the relevant steps", "phase 2")
    assert_rule(routing, "gaps remain", "phase 5", "unknown", "provisional")


@pytest.mark.contract("CAP-DIST-essential-bundle#coordinated-product-review")
def test_coordinated_review_keeps_the_design_brief_independent() -> None:
    router = (SKILL / "SKILL.md").read_text()
    assert_rule(router, "kit-orchestrate", "references/orchestration.md")
    guidance = (SKILL / "references/orchestration.md").read_text()
    assert_rule(guidance, "`scout`", "read-only", "evidence")
    assert_rule(guidance, "alternatives", "major design fork", "`moonshot-designer`")
    assert_rule(guidance, "investigations", "design", "in parallel")
    assert_rule(guidance, "fresh context", "without inherited conversation")
    assert_rule(guidance, "cannot isolate", "report", "avoid claiming independence")
    assert_rule(guidance, "`moonshot-designer`", "only", "goal", "outcomes", "constraints")
    assert_rule(
        guidance, "`moonshot-designer`", "if `.devkit/managed/essential/moonshot.md` is available", "one design call"
    )
    assert_rule(guidance, "otherwise", "extreme numeric or structural target", "replace", "unbound")
    assert_rule(guidance, "withhold", "baseline", "acceptance threshold", "unless", "binding constraints")
    assert_rule(guidance, "otherwise", "before dispatch", "reserve", "within budget")
    assert_rule(guidance, "someone other than the designer", "test the riskiest assumption")
    assert_rule(guidance, "if blocked", "hypothesis as untested", "reusable mechanisms", "even on failure")
    assert "`/kit-moonshot`" not in guidance
    assert_rule(guidance, "exclude", "repository paths", "code", "rules", "scout findings")
    assert_rule(guidance, "assumptions", "evidence")
    assert_rule(guidance, "role is unavailable", "another available subagent", "report the replacement", "lacks")
    assert_rule(guidance, "if none is available", "solo ideation", "coordinator's own")


@pytest.mark.contract("CAP-DIST-essential-bundle#product-review-decision")
def test_recommendation_compares_recovery_and_names_a_reversing_test() -> None:
    router = (SKILL / "SKILL.md").read_text()
    assert_rule(router, "observations", "assumptions")
    assert_rule(router, "baseline", "combined design", "minimum option", "failure", "recovery")
    assert_rule(router, "strongest counterevidence", "test", "reverse")
