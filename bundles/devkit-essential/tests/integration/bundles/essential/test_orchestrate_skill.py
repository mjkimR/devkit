"""The ``kit-orchestrate`` skill: the orchestration stance plus dispatch, a roster, routing and host checks.

The manifest cannot deploy one source twice, so the skill carries its own copy of the stance and this test holds
it byte-identical to the stance document.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest
import yaml
from distsupport.guidance import assert_rule

PACKAGE = Path(__file__).resolve().parents[4]
BUNDLE = PACKAGE / "src/devkit_essential/bundles/essential/bundle"
STANCE = BUNDLE / "orchestration.md"
SKILL = BUNDLE / "skills/kit-orchestrate"
SUBAGENTS = ("role-worker", "scout", "reviewer", "implementer", "moonshot-designer")
ONE_SOURCE = "CAP-DIST-essential-bundle#one-stance-source"
ROUTING = "CAP-DIST-essential-bundle#orchestrate-routing"
MISSING = "CAP-DIST-essential-bundle#missing-generic-subagent-in-orchestrate"
REVIEW_TIMING = "CAP-DIST-essential-bundle#review-timing"
ACTIVE = "CAP-DIST-essential-bundle#active-delegation"
UNIT_SIZE = "CAP-DIST-essential-bundle#unit-size"
EARLY = "CAP-DIST-essential-bundle#early-dispatch"
WHILE_RUNNING = "CAP-DIST-essential-bundle#coordination-while-subagents-run"
BROADER = "CAP-DIST-essential-bundle#broader-delegation-on-request"
PLAIN = "CAP-DIST-essential-bundle#plain-invocation"
OUTSIDE_LIMITS = "CAP-DIST-essential-bundle#outside-limits"
BATCH = "CAP-DIST-essential-bundle#batch-comparison"
REPAIR = "CAP-DIST-essential-bundle#repair-of-failed-checks"
LEADS = "CAP-DIST-essential-bundle#leads-on-request"
LEAD_DEPTH = "CAP-DIST-essential-bundle#lead-depth"
LEAD_FALLBACK = "CAP-DIST-essential-bundle#lead-fallback"
LEAD_BOUNDS = "CAP-DIST-essential-bundle#lead-dispatch-bounds"
LEAD_ATTRIBUTION = "CAP-DIST-essential-bundle#lead-attribution"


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


@pytest.mark.contract(PLAIN)
def test_no_mode_or_mode_syntax_remains() -> None:
    text = _skill().lower().replace("failure modes", "")
    assert not re.search(r"\bfast\b|\bmodes?\b|\blevels?\b|\$arguments", text)


@pytest.mark.contract(PLAIN)
def test_the_description_is_plain_and_explicit_only() -> None:
    description = yaml.safe_load(_skill().split("---\n", 2)[1])["description"]
    assert_rule(
        description,
        "coordinates subagents for the current task or a supplied task",
        "use only when the user explicitly invokes /kit-orchestrate with or without a task",
    )
    assert "`" not in description


@pytest.mark.contract(OUTSIDE_LIMITS, PLAIN)
def test_outside_limits_win_and_a_missing_task_starts_nothing() -> None:
    dispatch = _section(_skill(), "Dispatch")
    assert_rule(dispatch, "limits from a parent agent or the active workflow", "override")
    assert_rule(dispatch, "no task is given or under discussion", "ask for one", "start nothing")


@pytest.mark.contract(EARLY)
def test_the_task_is_split_before_deep_reading_and_dispatched_together() -> None:
    dispatch = _section(_skill(), "Dispatch")
    assert_rule(dispatch, "quick lookups you need to split it", "split the task into units", "before deeper reading")
    assert not re.search(r"at most \w+ quick lookups|\bthree\b", dispatch)
    assert_rule(dispatch, "unit", "one question or one change", "its own finish condition")
    assert_rule(dispatch, "in one line", "starting now", "a limit removed")
    assert_rule(dispatch, "all ready handoffs in one message", "host's limit", "queue the rest")
    assert dispatch.index("quick lookups") < dispatch.index("all ready handoffs")


@pytest.mark.contract(ACTIVE)
def test_the_coordinator_hands_off_every_unit_of_hands_on_work() -> None:
    dispatch = _section(_skill(), "Dispatch")
    assert_rule(dispatch, "hand off every unit of hands-on work", "exploration, edits, tests and research")
    assert_rule(dispatch, "hand off every unit", "whatever its size", "remaining steps of a chain in order")
    assert_rule(dispatch, "in doubt", "hand it off")


@pytest.mark.contract(ACTIVE)
def test_the_coordinator_does_only_a_closed_list_itself() -> None:
    skill = _skill()
    dispatch = _section(skill, "Dispatch")
    assert_rule(dispatch, "unless the host has no subagents", "do only the following yourself")
    own = [line for line in dispatch.splitlines() if line.startswith("   - ")]
    assert len(own) == 3, own
    assert_rule(dispatch, "plan and decisions", "integrate results", "talk to the user")
    assert_rule(dispatch, "quick lookups in step 1")
    assert_rule(
        dispatch,
        "single trivial action",
        "brief would take longer than the action",
        "unless the workflow requires delegation or independent verification",
    )
    assert_rule(dispatch, "several trivial actions in a row", "one unit", "together")
    for loophole in (
        "inline",
        "small unit",
        "short unit",
        "large unit",
        "remaining unit",
        "strict chain",
        "small steps",
        "for yourself",
        "overlaps it",
    ):
        assert loophole not in skill.lower(), loophole
    allowed = ("do only the following yourself", "Synthesize the conclusions yourself", "one owner at a time")
    for line in skill.splitlines():
        assert "yourself" not in line or any(phrase in line for phrase in allowed), line


@pytest.mark.contract(WHILE_RUNNING)
def test_the_coordinator_takes_no_hands_on_unit_while_subagents_run() -> None:
    dispatch = _section(_skill(), "Dispatch")
    assert_rule(
        dispatch,
        "while subagents run",
        "prepare the next handoffs",
        "integrate arriving results",
        "take on no hands-on unit",
    )
    assert_rule(dispatch, "dependent unit", "its own inputs arrive", "not when every subagent is done")
    assert_rule(dispatch, "results conflict", "both claims", "evidence")


@pytest.mark.contract(UNIT_SIZE, ROUTING)
def test_steps_without_a_coordinator_decision_are_one_unit() -> None:
    skill = _skill()
    assert_rule(
        _section(skill, "Dispatch"),
        "dependent steps that need no decision of yours between them",
        "finding a cause, fixing it and running its check",
        "one unit for one subagent",
        "do not split them into a `scout` and then an `implementer`",
    )
    routing = _section(skill, "Routing")
    assert_rule(
        routing,
        "defect needs fixing and its cause is unknown",
        "one `implementer`",
        "the investigation, the fix and its check",
        "read scope wide enough to find the cause",
        "write scope",
    )
    assert_rule(routing, "`scout`", "whose answers you need", "decide", "split")


@pytest.mark.contract(BROADER)
def test_a_request_for_broader_delegation_starts_more_distinct_subagents() -> None:
    assert_rule(
        _section(_skill(), "Dispatch"),
        "user asks for more active or broader delegation",
        "finer",
        "more subagents up to the host's limit",
        "distinct assignment",
        "unless a selected pattern needs competing attempts",
    )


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
    assert_rule(routing, "investigation", "parallel read-only `scout` calls", "one question per scout")
    assert_rule(
        routing,
        "non-trivial code change",
        "disjoint write scopes",
        "`implementer`",
        "local checks",
        "collect the changes and check results",
    )
    assert_rule(
        routing,
        "alternatives",
        "major design fork",
        "`moonshot-designer`",
        "leave out repository paths, code and rules",
    )
    assert_rule(
        routing, "`moonshot-designer`", "if `.devkit/managed/essential/moonshot.md` is available", "one design call"
    )
    assert_rule(routing, "otherwise", "extreme numeric or structural target", "replace", "unbound")
    assert_rule(routing, "withhold", "baseline", "acceptance threshold", "unless", "binding constraints")
    assert_rule(routing, "otherwise", "before dispatch", "reserve", "within budget")
    assert_rule(routing, "someone other than the designer", "test the riskiest assumption")
    assert_rule(routing, "if blocked", "hypothesis as untested", "reusable mechanisms", "even on failure")
    assert "`/kit-moonshot`" not in routing


@pytest.mark.contract(ROUTING, REVIEW_TIMING)
def test_implementation_does_not_trigger_review_or_rework() -> None:
    routing = _section(_skill(), "Routing")
    assert_rule(routing, "do not start code review or rework", "the user, the task or another invoked skill")
    assert_rule(
        routing, "requested review or independent verification", "`reviewer`", "revision", "criteria", "its rules"
    )
    assert not (SKILL / "roles/code-reviewer.md").exists()
    for directive in ("roles/code-reviewer.md", "`P1`", "`P2`", "`P3`", "round two"):
        assert directive not in _skill()


@pytest.mark.contract(REPAIR)
def test_a_failed_check_is_repaired_while_attempts_bring_evidence() -> None:
    dispatch = _section(_skill(), "Dispatch")
    assert_rule(dispatch, "required check of a change fails", "hand off a repair", "failure output", "not rework")
    assert_rule(dispatch, "continue while each attempt narrows the cause or leaves less broken")
    assert_rule(dispatch, "earlier failure returns or nothing improves", "change the approach")
    assert_rule(dispatch, "no progress either", "stop and report what stays broken", "what would unblock it")


@pytest.mark.contract(BATCH)
def test_writer_results_are_checked_with_a_batch_comparison_as_the_default() -> None:
    boundaries = _section(_skill(), "Boundaries")
    assert_rule(
        boundaries, "when writers finish", "check the actual changes against", "reported paths and assigned scopes"
    )
    assert_rule(boundaries, "good default", "`Host projection: native.`", "not `native`", "emulated or unverified")
    assert_rule(boundaries, "`git status`", "`git diff`", "before the first writer of a batch starts", "once after")
    assert_rule(boundaries, "git rev-parse HEAD", "git diff <before> <after>", "worktree is clean")
    assert_rule(boundaries, "batch ends when no writer is running")
    assert_rule(boundaries, "outside its write scope", "failure")


@pytest.mark.contract(BATCH)
def test_shared_checkout_changes_require_attribution_before_reporting_a_violation() -> None:
    boundaries = _section(_skill(), "Boundaries")
    assert_rule(boundaries, "readers and writers", "authorized concurrent edits", "uncertain attribution", "confirmed")


@pytest.mark.contract(MISSING)
def test_a_missing_generic_subagent_is_replaced_and_reported() -> None:
    assert_rule(
        _section(_skill(), "Boundaries"),
        "not available on the host",
        "another available subagent",
        "same boundaries",
        "tell the user what changed",
        "no isolation or independence that the replacement lacks",
        "host has no subagents, do the work directly and say so",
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
    assert_rule(
        _section(skill, "Routing"), "`moonshot-designer`", "fresh-context", "independent reviewers", "preferred verdict"
    )
    boundaries = _section(skill, "Boundaries")
    assert_rule(boundaries, "role file", "invoked `SKILL.md`", "locate and verify", "absolute path")
    assert_rule(boundaries, "role file", "absolute path", "read boundary", "read it first")


@pytest.mark.contract(BATCH)
def test_readers_are_compared_only_on_suspicion() -> None:
    boundaries = _section(_skill(), "Boundaries")
    assert_rule(boundaries, "`scout` and `reviewer` assignments need no comparison of their own")
    assert_rule(
        boundaries, "suggests that one of them wrote", "`git log`, `git status` and `git diff`", "cannot attribute"
    )


@pytest.mark.contract(ROUTING)
def test_small_tasks_have_a_bounded_route_without_bypassing_required_delegation() -> None:
    routing = _section(_skill(), "Routing")
    assert_rule(routing, "small edit", "non-code change", "`implementer`", "verification command")
    assert_rule(routing, "standalone tests", "`role-worker`", "command", "no source edits")


@pytest.mark.contract(LEADS)
def test_a_request_for_leads_starts_one_concurrent_lead_per_independent_task() -> None:
    leads = _section(STANCE.read_text(), "Leads")
    assert_rule(leads, "only when the user asks for them", '"with lead"', "otherwise assign every task directly")
    assert_rule(leads, "one `role-worker` as the lead of each independent task", "together", "host's limit", "queue")
    assert_rule(leads, "write boundaries of concurrent leads disjoint")
    assert_rule(leads, "splits the task", "dispatches the parts to subagents", "integrates and checks their results")
    assert_rule(_section(_skill(), "Routing"), "user asks for leads", "each independent task to its lead")


@pytest.mark.contract(LEAD_DEPTH)
def test_deeper_nesting_is_an_exception_and_workflow_limits_win() -> None:
    leads = _section(STANCE.read_text(), "Leads")
    assert_rule(
        leads,
        "return only to you",
        "unless deeper nesting clearly helps",
        "start no other lead",
        "keep its subagents from delegating",
    )
    assert_rule(leads, "active workflow limits delegation more tightly", "its limits override this section")


@pytest.mark.contract(LEAD_FALLBACK)
def test_leads_fall_back_to_direct_assignment_with_a_notice() -> None:
    leads = _section(STANCE.read_text(), "Leads")
    assert_rule(leads, "no parts worth separate subagents", "in one line", "assign that work directly")
    assert_rule(leads, "host cannot start a subagent from a subagent", "assign that work directly")


@pytest.mark.contract(LEAD_ATTRIBUTION)
def test_a_lead_and_its_subagents_are_compared_as_one_writer() -> None:
    boundaries = _section(_skill(), "Boundaries")
    assert_rule(boundaries, "a lead and its subagents as one writer", "assigned paths are the lead's")
    assert_rule(boundaries, "lead and its subagents", "not `native`", "may start a writer whose status is not")
    assert_rule(boundaries, "combined changed paths")


@pytest.mark.contract(LEAD_BOUNDS)
def test_a_lead_keeps_its_writers_apart_and_repairs_failed_parts() -> None:
    leads = _section(STANCE.read_text(), "Leads")
    assert_rule(leads, "runs together get disjoint write boundaries", "overlapping parts run in sequence")
    assert_rule(
        leads,
        "check of a part fails",
        "narrows the cause or leaves less broken",
        "changes the approach",
    )
    assert_rule(leads, "no progress either", "reports what stays broken")
