"""The ``orchestrate`` skill: the orchestration stance plus a roster, routing and host checks.

The manifest cannot deploy one source twice, so the skill carries its own copy of the stance and this test holds
it byte-identical to the stance document.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from distsupport.guidance import assert_rule

PACKAGE = Path(__file__).resolve().parents[4]
BUNDLE = PACKAGE / "src/devkit_essential/bundles/essential/bundle"
STANCE = BUNDLE / "orchestration.md"
SKILL = BUNDLE / "skills/orchestrate"
SUBAGENTS = ("role-worker", "scout", "reviewer", "implementer", "moonshot")
ONE_SOURCE = "CAP-DIST-essential-bundle#one-stance-source"
ROUTING = "CAP-DIST-essential-bundle#orchestrate-routing"
REVIEWER_ROLE = "CAP-DIST-essential-bundle#code-reviewer-role"
MISSING = "CAP-DIST-essential-bundle#missing-generic-subagent-in-orchestrate"


def _skill() -> str:
    return (SKILL / "SKILL.md").read_text()


def _section(text: str, heading: str) -> str:
    start = text.index(f"\n## {heading}\n")
    end = text.find("\n## ", start + 1)
    return text[start : end if end != -1 else len(text)]


@pytest.mark.contract(ONE_SOURCE)
def test_the_skill_carries_the_stance_document_byte_identically() -> None:
    stance = STANCE.read_bytes()
    carried = stance[stance.index(b"## Who orchestrates") :]
    assert carried.rstrip().endswith(b"instead of redoing it.")
    assert carried in (SKILL / "SKILL.md").read_bytes()


@pytest.mark.contract(ROUTING)
def test_the_roster_names_the_five_generic_subagents() -> None:
    roster = _section(_skill(), "Roster")
    for name in SUBAGENTS:
        assert f"- `{name}`:" in roster, name


@pytest.mark.contract(ROUTING)
def test_routing_sends_each_task_type_to_its_subagent() -> None:
    routing = _section(_skill(), "Routing")
    assert_rule(routing, "investigation", "parallel read-only `scout` calls")
    assert_rule(
        routing,
        "non-trivial code change",
        "disjoint write scopes",
        "`implementer`",
        "independent `reviewer`",
        "[roles/code-reviewer.md](roles/code-reviewer.md)",
    )
    assert_rule(
        routing, "alternatives", "major design fork", "`moonshot`", "leave out repository paths, code and rules"
    )


@pytest.mark.contract(ROUTING)
def test_the_reviewer_role_is_skill_local_and_linked_relative_to_the_skill() -> None:
    assert "](roles/code-reviewer.md)" in _skill()
    assert (SKILL / "roles/code-reviewer.md").is_file()


@pytest.mark.contract(ROUTING)
def test_a_non_native_host_checks_the_working_tree_around_every_writer() -> None:
    boundaries = _section(_skill(), "Boundaries")
    assert_rule(boundaries, "not `native`", "`git status`", "`git diff`", "before and after every writer")
    assert_rule(boundaries, "outside its write scope", "failure")


@pytest.mark.contract(MISSING)
def test_a_missing_generic_subagent_stops_the_delegation_without_substitution() -> None:
    assert_rule(
        _section(_skill(), "Boundaries"),
        "not available on the host",
        "stop that delegation",
        "report the missing subagent",
        "never substitute another subagent type",
    )


@pytest.mark.contract(REVIEWER_ROLE)
def test_the_code_reviewer_role_grades_reachable_defects_and_clear_payoffs() -> None:
    role = (SKILL / "roles/code-reviewer.md").read_text()
    assert_rule(role, "`P1` only", "defect or regression", "reachable input or call path")
    assert_rule(role, "`P2` only", "maintainability change with a clear payoff")
    assert_rule(role, "drop speculative guards", "style remarks")
    assert_rule(role, "ends at `P1=0`", "after the second round")
