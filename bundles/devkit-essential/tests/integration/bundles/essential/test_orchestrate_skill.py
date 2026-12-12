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
    skill = (SKILL / "SKILL.md").read_bytes()
    assert b"## Replies to the user" in carried
    assert skill[skill.index(b"## Who orchestrates") : skill.index(b"\n## Roster")] == carried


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


@pytest.mark.contract(REVIEWER_ROLE, "CAP-DIST-essential-bundle#optional-review-evidence")
def test_optional_grade_requires_local_evidence_after_higher_grades() -> None:
    grading = _section((SKILL / "roles/code-reviewer.md").read_text(), "Grading")
    assert_rule(grading, "`P1`", "contradiction of the stated intent")
    assert_rule(
        grading,
        "if neither applies",
        "optional `P3`",
        "reachable use at `file:line`",
        "code evidence",
        "local ambiguity or unnecessary step",
        "low-risk, behavior-preserving local fix",
        "`timeout_ms`",
        "wrong units is `P1`",
        "drop a preference for `delay`",
    )
    assert_rule(grading, "drop speculative guards", "unreachable", "taste", "formatter or linter")
    assert_rule(grading, "drop all other candidates", "never pad")


@pytest.mark.contract("CAP-DIST-essential-bundle#reviewer-return")
def test_reviewer_counts_all_three_grades_per_round() -> None:
    output = _section((SKILL / "roles/code-reviewer.md").read_text(), "Return")
    assert_rule(output, "`P1`, `P2`, optional `P3` order", "`file:line`", "trigger or evidence", "suggested fix")
    assert_rule(output, "each round", "`P1=<n> P2=<n> P3=<n>`", "including zeros")
    assert "`P1=<n> P2=<n>`" not in output


@pytest.mark.contract("CAP-DIST-essential-bundle#bounded-review-rework")
def test_both_sides_bound_automatic_rework_to_first_round_defects() -> None:
    role = (SKILL / "roles/code-reviewer.md").read_text()
    assert_rule(_section(role, "Procedure"), "round two", "earlier `P1`", "only changes", "no new `P3`")
    assert_rule(_section(role, "Return"), "only `P1`", "`P1=0`", "second round", "caller to decide")
    routing = _section(_skill(), "Routing")
    assert_rule(routing, "round one", "send only `P1`", "`implementer`")
    assert_rule(routing, "round two", "earlier `P1`", "regressions", "without collecting new `P3`")
    assert_rule(routing, "`P1=0` or after two rounds", "evidence", "caller to decide", "unconverged")


@pytest.mark.contract("CAP-DIST-essential-bundle#remaining-suggestions")
def test_caller_still_sees_surviving_suggestions_after_a_clean_second_round() -> None:
    assert_rule(
        _section(_skill(), "Routing"),
        "when review ends",
        "still-applicable `P2` then optional `P3` once",
        "across rounds",
        "removing duplicates",
        "invalidated by fixes",
    )
