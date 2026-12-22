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
        "local checks",
        "collect the changes and check results",
    )
    assert_rule(
        routing, "alternatives", "major design fork", "`moonshot`", "leave out repository paths, code and rules"
    )


@pytest.mark.contract(ROUTING)
def test_implementation_does_not_trigger_review_or_rework() -> None:
    routing = _section(_skill(), "Routing")
    assert_rule(routing, "do not start code review or rework", "task or another invoked skill", "under its rules")
    assert not (SKILL / "roles/code-reviewer.md").exists()
    for directive in ("roles/code-reviewer.md", "`P1`", "`P2`", "`P3`", "round two"):
        assert directive not in _skill()


@pytest.mark.contract(ROUTING)
def test_a_non_native_host_checks_the_working_tree_around_every_writer() -> None:
    boundaries = _section(_skill(), "Boundaries")
    assert_rule(boundaries, "not `native`", "`git status`", "`git diff`", "before and after every writer")
    assert_rule(boundaries, "every writer", "git rev-parse HEAD", "git diff <before> <after>", "worktree is clean")
    assert_rule(boundaries, "outside its write scope", "failure")


@pytest.mark.contract(ROUTING)
def test_shared_checkout_changes_require_attribution_before_reporting_a_violation() -> None:
    boundaries = _section(_skill(), "Boundaries")
    assert_rule(boundaries, "readers and writers", "authorized concurrent edits", "uncertain attribution", "confirmed")


@pytest.mark.contract(MISSING)
def test_a_missing_generic_subagent_stops_the_delegation_without_substitution() -> None:
    assert_rule(
        _section(_skill(), "Boundaries"),
        "not available on the host",
        "stop that delegation",
        "report the missing subagent",
        "never substitute another subagent type",
    )


@pytest.mark.contract("CAP-DIST-essential-bundle#selective-pattern-loading")
def test_named_pattern_precedes_the_sequential_shortcut() -> None:
    selection = _section(STANCE.read_text(), "Pattern selection")
    assert_rule(selection, "workflow names a pattern", "directly", "even for simple or sequential work")
    assert_rule(selection, "otherwise", "skip pattern files", "needs no collaboration method")
    assert selection.index("workflow names a pattern") < selection.index("skip pattern files")


@pytest.mark.contract(ROUTING)
def test_independent_and_file_based_assignments_keep_their_boundaries() -> None:
    skill = _skill()
    selection = _section(skill, "Pattern selection")
    assert_rule(selection, "fresh context", "without parent conversation", "disclose the limitation")
    assert_rule(selection, "read and write boundaries", "permitted actions", "stop condition", "absolute paths")
    assert_rule(_section(skill, "Routing"), "`moonshot`", "fresh-context", "independent reviewers", "preferred verdict")
    boundaries = _section(skill, "Boundaries")
    assert_rule(boundaries, "role file", "invoked `SKILL.md`", "locate and verify", "absolute path")
    assert_rule(boundaries, "role file", "absolute path", "read boundary", "read it first")
    assert_rule(boundaries, "every host", "before and after", "`reviewer`", "`scout`", "index", "HEAD")


@pytest.mark.contract(ROUTING)
def test_small_tasks_have_a_bounded_route_without_bypassing_required_delegation() -> None:
    routing = _section(_skill(), "Routing")
    assert_rule(routing, "inline", "duplicate", "neither delegation nor independent verification")
    assert_rule(routing, "small edit", "non-code change", "`implementer`", "verification command")
    assert_rule(routing, "standalone tests", "`role-worker`", "command", "no source edits")
