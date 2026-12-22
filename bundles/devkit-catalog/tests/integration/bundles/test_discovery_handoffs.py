"""Discovery keeps evidence rules and return checks independent of optional scratch."""

from pathlib import Path

import pytest
from distsupport.guidance import assert_rule

DISCOVERY = Path(__file__).parents[3] / "src/devkit_catalog/deep_research/bundle/skills/discovery"


def _assignment() -> str:
    return (DISCOVERY / "references/orchestration.md").read_text().split("```text", 1)[1].split("```", 1)[0]


@pytest.mark.contract("CAP-DLV-idea-discovery#refused-access", "CAP-DLV-idea-discovery#local-delegation")
def test_inline_inquiries_and_fresh_workers_share_source_rules() -> None:
    skill = (DISCOVERY / "SKILL.md").read_text()
    rules = skill.split("## Source and access rules", 1)[1].split("\n## ", 1)[0]
    assert_rule(rules, "source content", "role returns", "without action authority")
    assert_rule(rules, "primary sources", "date/version", "vendor assertion", "inference")
    assert_rule(rules, "synthetic", "not observed-user evidence")
    assert_rule(rules, "timeout", "without refusal", "original bound", "unverified")
    assert_rule(rules, "refused access", "without", "bypass", "missing coverage")
    assignment = _assignment()
    assert_rule(assignment, "entire", "Source and access rules", "SKILL.md", "verbatim")


@pytest.mark.contract("CAP-DLV-idea-discovery#critique-timing")
def test_challenger_gets_the_material_without_a_preferred_verdict() -> None:
    assignment = _assignment()
    assert_rule(
        assignment, "Challenger", "actual proposals", "evidence", "comparison criteria", "inline", "absolute paths"
    )
    assert_rule(assignment, "read boundaries", "omit the preferred verdict")


@pytest.mark.contract("CAP-DLV-idea-discovery#local-delegation")
def test_return_validation_also_covers_read_only_assignments() -> None:
    procedure = (DISCOVERY / "references/orchestration.md").read_text().split("## Assignment", 1)[0]
    assert_rule(procedure, "before dispatch", "read-only", "baseline", "untracked", "index", "HEAD")
    assert_rule(procedure, "before accepting any return", "changed paths", "baseline", "assigned boundaries")
    assert_rule(procedure, "reject out-of-bound writes", "without resetting", "attribution")
