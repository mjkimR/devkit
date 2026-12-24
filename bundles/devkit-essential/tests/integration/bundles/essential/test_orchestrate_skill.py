"""The ``orchestrate`` skill: the orchestration stance plus modes, dispatch, a roster, routing and host checks.

The manifest cannot deploy one source twice, so the skill carries its own copy of the stance and this test holds
it byte-identical to the stance document.
"""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml
from distsupport.guidance import assert_rule

PACKAGE = Path(__file__).resolve().parents[4]
BUNDLE = PACKAGE / "src/devkit_essential/bundles/essential/bundle"
STANCE = BUNDLE / "orchestration.md"
SKILL = BUNDLE / "skills/orchestrate"
SUBAGENTS = ("role-worker", "scout", "reviewer", "implementer", "moonshot")
ONE_SOURCE = "CAP-DIST-essential-bundle#one-stance-source"
ROUTING = "CAP-DIST-essential-bundle#orchestrate-routing"
MISSING = "CAP-DIST-essential-bundle#missing-generic-subagent-in-orchestrate"
REVIEW_TIMING = "CAP-DIST-essential-bundle#review-timing"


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


def test_only_the_fast_forms_select_fast_mode() -> None:
    skill = _skill()
    mode = _section(skill, "Mode")
    assert_rule(mode, "start with exactly `fast:`", "remove", "before reading the rest as the task")
    assert_rule(mode, "only `fast` or `fast:`", "fast mode", "task already under discussion")
    assert_rule(mode, "otherwise", "default", "every word as the task", "`fast refresh is broken`")
    assert_rule(mode, "unrelated", "model-speed setting")
    assert_rule(mode, "parent agent", "active workflow", "override either mode")
    assert skill.index("\n## Mode\n") < skill.index("\n## Who orchestrates\n")


def test_the_description_tells_the_user_what_fast_costs_and_keeps() -> None:
    description = yaml.safe_load(_skill().split("---\n", 2)[1])["description"]
    assert_rule(
        description,
        "`fast:`",
        "only `fast`",
        "finish sooner",
        "more subagents and tokens",
        "same checks",
        "no added review",
        "use only when the user explicitly invokes /orchestrate",
    )


def test_both_modes_split_before_deep_reading_and_dispatch_together() -> None:
    dispatch = _section(_skill(), "Dispatch")
    assert_rule(dispatch, "at most three quick lookups", "split the task into units", "before deeper reading")
    assert_rule(dispatch, "unit", "one question or one change", "its own finish condition")
    assert_rule(dispatch, "in one line", "the mode", "starting now", "a limit removed")
    assert_rule(dispatch, "all ready handoffs in one message", "host's limit", "queue the rest")
    assert dispatch.index("quick lookups") < dispatch.index("all ready handoffs")


@pytest.mark.contract(ROUTING)
def test_dispatch_alone_decides_which_units_stay_inline() -> None:
    skill = _skill()
    dispatch = _section(skill, "Dispatch")
    assert_rule(
        dispatch,
        "hand off each large unit",
        "clearly takes longer than briefing a subagent",
        "even when nothing overlaps it",
        "out of your context",
        "large steps of a chain in order",
    )
    assert_rule(
        dispatch,
        "inline",
        "only on a small unit or a chain of small steps",
        "workflow requires neither delegation nor independent verification",
    )
    assert "strict chain" not in skill
    assert "inline" not in skill.replace(dispatch, "")


def test_the_coordinator_keeps_working_without_duplicating_a_handoff() -> None:
    dispatch = _section(_skill(), "Dispatch")
    assert_rule(dispatch, "work on a remaining unit", "never one already handed out")
    assert_rule(dispatch, "host blocks you while subagents run", "hand that unit off too")
    assert_rule(dispatch, "dependent unit", "its own inputs arrive", "not when every subagent is done")
    assert_rule(dispatch, "results conflict", "both claims", "evidence")


def test_fast_mode_adds_bounded_handoffs_in_one_separable_section() -> None:
    skill = _skill()
    fast = _section(skill, "Fast mode")
    assert_rule(fast, "only in fast mode")
    assert_rule(fast, "hand off any unit", "overlap other work", "bring the finish forward", "even slightly")
    assert_rule(fast, "split the longest investigation", "joining its parts is quick")
    assert_rule(fast, "read-only work", "one step ahead", "drop it if its assumption fails")
    assert_rule(fast, "up to three plausible causes", "evidence", "not its arrival order")
    assert_rule(fast, "keep only a short unit")
    assert_rule(fast, "alone blocks progress", "narrower question", "without redoing the delegated unit")
    assert_rule(fast, "never speculate with edits")
    assert_rule(fast, "extra", "only because fast mode is on", "step-ahead start", "finer split", "additional cause")
    assert_rule(
        fast,
        "no more extra subagents than units the default would hand off",
        "one uncertain cause may always use up to three investigations in total",
    )
    rest = skill.replace(fast, "")
    for only_fast in ("even slightly", "one step ahead", "plausible causes", "narrower question", "extra subagents"):
        assert only_fast not in rest, only_fast


@pytest.mark.contract(REVIEW_TIMING)
def test_fast_mode_keeps_the_checks_and_authorizes_no_review() -> None:
    assert_rule(_section(_skill(), "Fast mode"), "same checks", "authorizes no review or rework")


@pytest.mark.contract(ROUTING)
def test_each_file_has_one_owner_and_a_shared_interface_settles_first() -> None:
    skill = _skill()
    assert_rule(_section(skill, "Boundaries"), "each file one owner", "including yourself")
    assert_rule(_section(skill, "Routing"), "settle any shared interface", "disjoint write scopes")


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


@pytest.mark.contract(ROUTING, REVIEW_TIMING)
def test_implementation_does_not_trigger_review_or_rework() -> None:
    routing = _section(_skill(), "Routing")
    assert_rule(
        routing, "do not start code review or rework", "the user, the task or another invoked skill", "under its rules"
    )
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


@pytest.mark.contract(ROUTING)
def test_readers_are_compared_once_per_batch_on_every_host() -> None:
    boundaries = _section(_skill(), "Boundaries")
    assert_rule(
        boundaries,
        "every host",
        "worktree, index and HEAD",
        "once before and once after each batch",
        "`scout`",
        "`reviewer`",
        "not around each one",
    )
    assert_rule(boundaries, "batch ends when no reader is running")
    assert_rule(boundaries, "comparison is unavailable", "report the unverified boundary")


@pytest.mark.contract(ROUTING)
def test_small_tasks_have_a_bounded_route_without_bypassing_required_delegation() -> None:
    routing = _section(_skill(), "Routing")
    assert_rule(routing, "small edit", "non-code change", "`implementer`", "verification command")
    assert_rule(routing, "standalone tests", "`role-worker`", "command", "no source edits")
