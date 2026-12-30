"""Settled decisions reach every agent, preserve Adaptive discretion outside project reading and are kept once (SPEC-decision-context)."""

from __future__ import annotations

import re

import pytest
from distsupport.guidance import assert_rule
from spec_support.bundle_text import BUNDLE, raw, text

from devkit_spec.features.proposals.services.body import carry_proposal_body, ensure_ac_ids
from devkit_spec.features.proposals.usecases.specs import spec_files

STEERING = "context/project-steering.md"
READING = f"`.devkit/managed/development/{STEERING}`"
CONTEXT = "context/settled-decisions.md"
DEPLOYED = f"`.devkit/managed/development/{CONTEXT}`"
DELEGATION = "skills/adaptive-dev/references/delegation.md"
RECORDS = "skills/spec/references/worker-records.md"
SESSION = "workflows/sdd-session-feature.md"
READERS = (
    "AGENTS.md",
    DELEGATION,
    "skills/spec-delegate/SKILL.md",
    "skills/spec-delegate/references/payload.md",
    RECORDS,
)


def _section(relative: str, heading: str) -> str:
    return raw(relative).split(f"\n## {heading}\n", 1)[1].split("\n## ", 1)[0]


@pytest.mark.parametrize("reader", READERS)
def test_a_reader_names_the_shipped_reference(reader: str) -> None:
    assert (BUNDLE / CONTEXT).is_file()
    assert DEPLOYED.strip("`") in raw(reader)


@pytest.mark.contract("CAP-HARN-agent-guidance#decisions-before-choices")
def test_the_constitution_leads_the_caller_to_the_reference() -> None:
    assert_rule(
        raw("AGENTS.md"),
        DEPLOYED,
        "a choice that a person could care about",
        "brief an agent or ask the user",
        "work without such a choice",
        "needs no read",
        "in adaptive development this read and its steps are recommendations",
    )
    find = _section(CONTEXT, "Find what bears on the work")
    assert_rule(find, "state the purpose", "`**Purpose.**` paragraph", "the user's request")
    assert_rule(find, "docs list --file <path>", "the entry the user invoked")
    assert_rule(find, "docs choices --owner <ID>", "docs choices --subject <key>", "only in its own scope")
    assert_rule(find, "current contracts and relevant Intent", "docs list --file")
    assert_rule(find, "direct decision", "cited as a source", "conflicts", "unclear", "changing", "rationale")
    assert_rule(find, "the ADRs they cite", "list decision", "metadata listing")


@pytest.mark.contract("CAP-HARN-agent-guidance#acting-on-a-brief")
@pytest.mark.contract("CAP-HARN-agent-guidance#questions-from-a-delegate")
def test_a_delegate_acts_on_its_brief_and_asks_only_for_a_commitment() -> None:
    assert_rule(raw("AGENTS.md"), "as a delegate", "**Do not re-ask**", "as the user's", "**Purpose**", "would miss it")
    act = _section(CONTEXT, "Act on a brief")
    assert_rule(act, "the user's decisions", "every case they cover", "no example names")
    assert_rule(act, "reversible means", "yourself")
    assert_rule(
        act,
        "return a question only if",
        "change such a decision",
        "two of them conflict",
        "a new value, a lasting cost or a protected freedom",
        "finish the work that does not depend on the answer",
    )
    assert_rule(act, "would miss the purpose", "say so in your return")


@pytest.mark.contract("CAP-HARN-agent-guidance#purpose-and-decisions-in-a-brief")
@pytest.mark.contract("CAP-DLV-delivery-roles#settled-decisions-in-leaf-briefs")
def test_every_sdd_brief_carries_the_purpose_and_the_decisions() -> None:
    payload = raw("skills/spec-delegate/references/payload.md")
    assert_rule(payload, "| `settled_decisions` |", "**Purpose**", "**Do not re-ask**", "every role", "PADR decisions")
    assert_rule(payload, "| `implementer` |", "**Do not re-ask** block")
    brief = _section(CONTEXT, "Brief an agent")
    assert_rule(brief, "**Do not re-ask**", "the cases it covers", "what stays open", "the source", '"none found"')
    assert_rule(brief, "leave out what cannot change the assignment", "without your opinion", "`moonshot-designer`")
    example = brief.split("```text\n", 1)[1].split("```", 1)[0]
    assert re.findall(r"^(Goal|Purpose|Do not re-ask):", example, re.MULTILINE) == ["Goal", "Purpose", "Do not re-ask"]


@pytest.mark.contract("CAP-HARN-agent-guidance#recommended-in-adaptive-development")
def test_adaptive_decision_lookup_stays_optional_outside_the_steering_read() -> None:
    assert_rule(raw(CONTEXT), "in adaptive development these steps are recommendations", "one line can be enough")
    assert_rule(_section(DELEGATION, "Brief"), "recommended when", "purpose", DEPLOYED, "this is no further limit")
    assert_rule(
        raw("AGENTS.md"), "as a delegate", "in adaptive development", "are recommendations", "bind there as before"
    )
    limits = _section(DELEGATION, "Limits")
    assert re.findall(r"^(\d+)\.", limits, re.MULTILINE) == ["1", "2", "3", "4", "5"]
    assert all(term not in limits.lower() for term in ("purpose", "brief", "settled"))
    assert_rule(limits, "if you set direction", "scope and reuse", READING)


@pytest.mark.contract("CAP-HARN-agent-guidance#explicit-orchestration-unchanged")
def test_explicit_orchestration_keeps_its_rules() -> None:
    assert_rule(
        raw(CONTEXT),
        "explicit `/kit-orchestrate` keeps its own rules",
        "hand off a longer lookup",
        "trivial action",
        "leave out the lines that this file adds",
    )


@pytest.mark.contract("CAP-HARN-agent-guidance#no-assumed-isolation")
def test_a_blind_check_is_never_assumed() -> None:
    assert_rule(raw("skills/spec-delegate/SKILL.md"), "copied messages", "must be blind", DEPLOYED)
    assert_rule(
        _section(CONTEXT, "Brief an agent"),
        "it stands alone",
        "every other input it received",
        "blind only if none of it bears on the result",
        "a separate session",
    )


@pytest.mark.contract("CAP-HARN-agent-guidance#answers-from-settled-decisions")
@pytest.mark.contract("CAP-DLV-proposal-planning#direction-tradeoff-question")
def test_the_host_answers_from_a_settled_decision() -> None:
    assert_rule(raw(RECORDS), "yourself (`by: host`)", "when a settled decision covers it")
    assert_rule(
        raw(RECORDS),
        "`Direction tradeoff:`",
        "a settled decision that the run missed ranks its options",
        "`choice: null` and `by: host`",
        "naming that decision",
    )
    assert_rule(_section(CONTEXT, "Answer and keep the answer"), "do not pass the question on", "worker-records.md")


@pytest.mark.contract("CAP-DLV-delivery-workflows#one-recorder-for-a-lasting-answer")
def test_one_run_records_a_lasting_answer_and_dropped_work_keeps_it() -> None:
    assert_rule(raw(RECORDS), "covers later cases", "the run that folds it", "once", "names that record")
    keep = _section(CONTEXT, "Answer and keep the answer")
    assert_rule(keep, "one Intent record", "without an ADR or PADR", "`decision-writing`", "approvals separate")
    for work, action in (
        ("Proposal Planning", "`target-docs.md`"),
        ("`spec` Unit", "carried draft"),
        ("SDD `session`", "section 4"),
        ("Adaptive", "`references/documents.md`"),
    ):
        assert_rule(keep, f"| {work} |", "ADR", "Intent", action)
    assert_rule(raw(RECORDS), "Intent record once", "by key", "any required ADR or PADR")
    assert_rule(raw("skills/spec/references/planning.md"), "any answer", "planning-folding.md", "Intent")
    folding = raw("skills/spec/references/planning-folding.md")
    assert_rule(folding, "without a recorded question or PADR", "complete Intent", "target-docs.md")
    assert_rule(raw("skills/spec-sync/SKILL.md"), "Intent draft", "without a promoted PADR", "docs choices")
    assert_rule(raw("skills/adaptive-dev/references/documents.md"), "later cases in Intent", "without an ADR")
    retirement = raw("skills/spec/references/feedback-retirement.md")
    assert_rule(retirement, "lasting answer", "same commit", "without a PADR")
    assert_rule(keep, "if the work is dropped", "carry its record to the base")
    discard = raw("skills/spec/references/branches.md").split("**Discard**", 1)[1]
    before, after = discard.split("Only then", 1)
    assert_rule(before, "accepted proposal", "depth-and-close.md", "proposal-rejection.md")
    assert_rule(before, "direct spec", "session", "remote-only", "already available", "existing authority")
    assert_rule(before, "branch-only lasting answer", "Intent", "supporting source", "base", "keep the branch")
    assert_rule(after, "close its pull request", "discard steps")
    for close in ("proposal-rejection", "depth-and-close"):
        route = raw(f"skills/spec/references/{close}.md")
        assert_rule(route, "the user gave for later cases", "Intent record", "without a PADR", "target-docs.md")
        assert_rule(route, "supporting", "ADR", "citations")


@pytest.mark.contract("CAP-DLV-delivery-workflows#a-session-has-no-unit-and-no-artifacts")
def test_both_session_texts_state_the_same_exception_for_a_lasting_answer() -> None:
    exception = re.compile(r"Lasting answer: when the user settles something for later cases, a .*? raises it\.")
    texts = [text(path).replace("`session` task", "session") for path in ("context/sdd.md", SESSION)]
    first, second = (exception.search(entry) for entry in texts)
    assert first and second and first[0] == second[0]
    for token in (
        "commit of its own",
        "add or widen the Intent record",
        "add an ADR only when required",
        "supersedes an ADR or changes a current rule",
    ):
        assert token in first[0]


@pytest.mark.contract("CAP-DLV-delivery-workflows#a-session-has-no-unit-and-no-artifacts")
def test_both_session_texts_state_the_same_lane_for_planned_rules_of_either_kind() -> None:
    lane = re.compile(r"Doc-first lane: with no production code change, a .*?(?= Lasting answer:)")
    texts = [text(path).replace("`session` task", "session") for path in ("context/sdd.md", SESSION)]
    first, second = (lane.search(entry) for entry in texts)
    assert first and second and first[0] == second[0]
    assert "`[planned]` rules of capability and invariant documents (`Replaces` replacements included)" in first[0]
    assert first[0].endswith("A planned rule in the `model` list of a model's manifest is excluded.")


@pytest.mark.contract("CAP-DLV-proposal-planning#decision-readings-in-criteria")
@pytest.mark.contract("CAP-DLV-delivery-workflows#decision-readings-in-the-spec")
def test_decision_scenario_travels_as_criteria_outside_the_design_notes() -> None:
    template = raw("templates/proposal.md")
    assert_rule(template, "## Acceptance Criteria", "### [AC-01]", "original clause", "observable check")
    planning = raw("skills/spec/references/planning.md")
    assert_rule(planning, "discover", "carry a decision into a unit", "acceptance criteria", "folding answers")
    carry = _section(CONTEXT, "Carry a decision into a Unit")
    assert_rule(
        carry,
        "trigger",
        "protected outcome",
        "exceptions",
        "accepted cost",
        "open choices",
        "original clause",
        "observable check",
        "stable reference",
    )
    assert_rule(carry, "verified absence", "effect", "sources checked")
    assert_rule(raw("skills/spec-specify/SKILL.md"), "before and after rewriting §4", "original clause", "ID", "PADR")

    heading = re.search(r"`(## Acceptance Criteria)`", template)
    assert heading
    scenario = (
        "### [AC-07] Keep the choice of method\n\n"
        "When changing a form, read ADR-example §4. Keep inline work possible at the cost of variation. "
        "Wording stays open. Verify submission without a delegate."
    )
    carried = carry_proposal_body(f"## Proposed Design & Impact\nSuggest a field.\n{heading[1]}\n{scenario}")
    acceptance, ids = ensure_ac_ids(carried.acceptance)
    assert ids == ["AC-07"]
    assert acceptance.strip() == scenario
    assert "Suggest a field" in carried.notes and "ADR-example" not in carried.notes

    files = spec_files("example", "Example", "2026-01-01", origin="Handoff", carried=carried)
    assert scenario in files["spec.md"].split("## 4. Acceptance Criteria")[1].split("## 5.")[0]
    assert "## 6." not in files["plan.md"]
    assert "AC-07" in files["tasks.md"]


@pytest.mark.contract("CAP-DLV-delivery-workflows#missing-inputs")
@pytest.mark.contract("CAP-DLV-delivery-workflows#reading-and-check-by-task")
def test_direct_spec_and_bugfix_recover_the_same_task_links() -> None:
    payload = _section("skills/spec-delegate/references/payload.md", "Developer readings")
    assert_rule(
        payload,
        "initial specification",
        "available criteria and originals",
        "feature skeleton",
        "spec-only bugfix",
        "no finished links",
        "characterize",
        "before implementation or reproduction",
    )
    assert_rule(payload, "implementation or reproduction", "_Requirements:", "§4", "§§1 and 6")
    specify = raw("skills/spec-specify/SKILL.md")
    assert_rule(specify, "direct spec", "incomplete transfer", "uncovered choices", "§4", "characterize", "plan-tasks")
    assert_rule(specify, "before editing", "reproduction test", "before a unit edit", "red before the fix")
    plan = raw("skills/spec-plan/SKILL.md")
    assert_rule(plan, "§4 and its originals", "before task links exist")
    assert_rule(
        plan,
        "unchanged effects",
        "only for uncovered",
        "without keyword or embedding search",
        "even on retry",
        "architecture",
    )
    assert_rule(plan, "ID", "original clause", "§1", "observable check", "§6", "reproduction")
    assert_rule(raw("skills/spec-tasks/SKILL.md"), "_Requirements:", "§4", "§1", "§6", "repair missing links")


@pytest.mark.contract("CAP-HARN-agent-guidance#assigned-readings")
@pytest.mark.contract("CAP-HARN-agent-guidance#original-before-edit")
def test_only_developers_get_the_readings_for_their_unit_edit() -> None:
    payload = "skills/spec-delegate/references/payload.md"
    assert_rule(raw(payload), "settled_decisions", "except `moonshot-designer`")
    readings = _section(payload, "Developer readings")
    assert_rule(readings, "in either case", "do not re-ask", "only the applicable", "original clauses", "checks")
    assert_rule(readings, "open each original", "permitted read scope")
    assert_rule(_section(CONTEXT, "Act on a brief"), "SDD Unit edit", "before a unit edit")
    edit = _section(CONTEXT, "Before a Unit edit")
    assert_rule(edit, "before the edit", "read the original clause", "restart", "replacements")


@pytest.mark.contract("CAP-HARN-agent-guidance#reuse-of-discovery")
@pytest.mark.contract("CAP-HARN-agent-guidance#coverage-of-new-effects")
@pytest.mark.contract("CAP-HARN-agent-guidance#unresolved-reading")
def test_a_shared_path_does_not_establish_coverage_or_authority() -> None:
    edit = _section(CONTEXT, "Before a Unit edit")
    assert_rule(edit, "entry, actor, choice", "combined effect", "unchanged checks", "same file", "typo")
    assert_rule(edit, "reuse verified discovery", "scope, effects and sources", "_Requirements:", "§§1 and 6")
    assert_rule(edit, "uncovered", "inaccessible", "superseded", "conflicting", "independent work", "caller", "host")
    assert_rule(edit, "fresh authorization", "without asking again", "current rules", "preserve", "report the gap")
    assert_rule(edit, "responsible person", "limits", "affected parties", "cost", "reversal")
    assert_rule(edit, "repair", "criterion", "plan", "assignment", "before resuming")
    assert_rule(edit, "independent review beyond the brief", "actual diff")


@pytest.mark.contract("CAP-HARN-agent-guidance#purpose-and-decisions-in-a-brief")
@pytest.mark.contract("CAP-HARN-agent-guidance#decisions-before-choices")
def test_only_evidence_can_start_with_an_open_question() -> None:
    assert_rule(raw("AGENTS.md"), "early SDD Scout evidence", "before completing")
    early = _section("skills/spec-delegate/references/payload.md", "Early Scout evidence")
    assert_rule(early, "Host or current activity worker", "directly", "before completing lookup")
    assert_rule(
        early, "purpose", "known constraints", "any known sources", "actor, entry and effect", "no decision list"
    )
    assert_rule(early, "starting points", "allowed read roots", "HEAD", "without decisions, delegation, writes")
    delegate = raw("skills/spec-delegate/SKILL.md")
    assert_rule(
        delegate, "reconcile coverage", "before deciding", "substantive brief", "originals", "exceptions", "reuse"
    )
    assert_rule(delegate, "gap, conflict", "hold the affected choice", "continue independent work")
    assert_rule(_section(CONTEXT, "Brief an agent"), "early Scout evidence only", "spec-delegate")
    payload = raw("skills/spec-delegate/references/payload.md")
    assert_rule(
        payload, "`settled_decisions`", "every role except `moonshot-designer`", "early Scout evidence", "only known"
    )
    assert_rule(early, "task_goal", "Purpose", "Do not re-ask", "relevant_files", "allowed_boundaries", "diff_scope")
    assert_rule(raw("skills/spec/references/planning.md"), "where effort allows", "before completing lookup")


@pytest.mark.contract("CAP-DLV-delivery-roles#early-scout-evidence")
def test_scout_evidence_is_bounded_and_a_miss_is_not_a_verified_absence() -> None:
    scout = raw("roles/scout.md")
    assert_rule(scout, "allowed_boundaries", "relevant_files", "diff_scope.head", "exceed the read roots")
    assert_rule(scout, "Find what bears on the work", "assigned effect", "exceptions", "replacements")
    assert_rule(scout, "early evidence", "without deciding, recommending, delegating or writing")
    assert_rule(scout, "checked scope", "sources", "empty page alone")
    assert_rule(scout, "actor, entry, effect", "full ID", "clause", "path:line", "cost", "exceptions")
    assert_rule(scout, "unverified_areas", "gap, conflict", "failed query", "needs_input", "failed")
    assert_rule(scout, "stale scope", "failed", "empty findings")
    assert_rule(scout, "unreadable file", "unreached scope")
    assert_rule(scout, "early evidence permits no writes", "for other work", "materials/", "requested artifact")


@pytest.mark.contract("CAP-DLV-delivery-roles#early-scout-evidence")
def test_preexisting_decision_edits_do_not_turn_into_commit_evidence() -> None:
    early = _section("skills/spec-delegate/references/payload.md", "Early Scout evidence")
    assert_rule(early, "commit", "working tree", "pre-existing edits", "HEAD")
    role = raw("roles/scout.md")
    assert_rule(role, "early evidence", "working tree", "commit", "discovery inputs", "before")
    assert_rule(role, "unchanged HEAD", "committed sources", "gap", "unrelated edits")
    assert_rule(role, "assumptions", "working tree", "commit", "affected paths")
    assert_rule(raw("skills/spec-delegate/SKILL.md"), "evidence", "same snapshot", "pre-existing edits")


@pytest.mark.contract("CAP-HARN-agent-guidance#assessment-of-alternatives")
def test_assessment_precedes_exclusion_and_never_authorizes_execution() -> None:
    planning = raw("skills/spec/references/planning.md")
    route = "Before excluding an option by rule, use “Assess an alternative”"
    assert planning.index(route) < planning.index("classify each divergence")
    assess = _section(CONTEXT, "Assess an alternative")
    assert_rule(assess, "actor and entry", "earlier edits", "Steering, Intent, Invariants", "project delegates")
    assert_rule(assess, "original human decision", "actual premises imply", "retest", "within its scope")
    assert_rule(assess, "still unattributed", "Host for verification", "independent work and conditional comparison")
    assert_rule(assess, "keeping the design", "purpose, risk, compatibility", "cost", "required transition")
    assert_rule(assess, "until the authorized change takes effect", "task, effect and duration", "required ADR")


@pytest.mark.contract("CAP-HARN-agent-guidance#scope-carried-into-work")
def test_an_execution_limit_travels_with_the_scenario_without_becoming_a_human_decision() -> None:
    template = raw("templates/proposal.md").split("`## Acceptance Criteria`", 1)[1]
    carry = _section(CONTEXT, "Carry a decision into a Unit")
    for instructions in (template, carry):
        assert_rule(instructions, "commitment or evidence gap", "current execution limit", "open means", "adoption")
    readings = _section("skills/spec-delegate/references/payload.md", "Developer readings")
    assert_rule(readings, "open means", "current execution limit", "evidence gaps separately from **Do not re-ask**")
    assert_rule(_section(CONTEXT, "Brief an agent"), "execution limits and evidence gaps outside **Do not re-ask**")

    scenario = (
        "### [AC-02] Preserve operator discretion\n\n"
        "Read policy §2. Operators may work alone despite variation. Today the tool permits two transfers. "
        "Propose a third only after comparing delay. Wait for an effective revision before using it. "
        "Check that direct work remains possible."
    )
    carried = carry_proposal_body(f"## Design\nPrefer teams.\n## Acceptance Criteria\n{scenario}")
    files = spec_files("example", "Example", "2026-01-01", origin="Handoff", carried=carried)
    assert scenario in files["spec.md"].split("## 4. Acceptance Criteria")[1].split("## 5.")[0]
    assert "two transfers" not in carried.notes
    assert "AC-02" in files["tasks.md"]


def test_designers_reuse_only_complete_current_project_readings() -> None:
    read = raw(STEERING)
    assert_rule(read, "project root", "even when working in a package", "direct entries", "docs/direction/steering/")
    assert_rule(read, "every active direct regular", "*.md", "in full", "README.md", "free prose", "declared values")
    assert_rule(read, "without a status as active", "retired, rejected and superseded", "proposals as direction only")
    assert_rule(read, "never select by summary", "package and area values separately", "background on demand")
    assert_rule(
        read, "same context", "current inventory", "content revisions", "new and changed", "removed or inactive"
    )
    assert_rule(read, "reassess", "context loss or uncertain freshness", "repeat the full read")
    assert_rule(read, "missing directory as empty", "never follow symlinks")
    assert_rule(read, "incomplete", "report the gap")
    assert_rule(read, "only the affected choice", "authorized reader", "independent work", "only permitted guidance")
    assert_rule(read, "reversible means", "Intent", "project grant", "moves or disappears", "unresolved departures")


def test_sdd_planning_and_specification_reach_project_goals_before_options() -> None:
    planning = raw("skills/spec/references/planning.md").split("## Evidence recheck")[0]
    assert_rule(planning, "the start of each turn", "`direct` Host or `planning-worker`")
    specify = raw("skills/spec-specify/SKILL.md").split("## 2.")[0]
    for entry in (planning, specify, raw("context/sdd.md")):
        assert_rule(entry, READING, "read project Steering in full", "before framing options")
    assert_rule(specify, "direct spec", "new or reopened design")
    assert_rule(raw("context/sdd.md"), "direct specification or Development", "during a repair")
    assert_rule(raw(STEERING), "settled design", "fix a typo", "skip the full read")


def test_adaptive_read_precedes_the_representative_check_after_routing() -> None:
    entry = raw("skills/adaptive-dev/SKILL.md")
    step = entry.split("3. Identify what the user asked", 1)[1].split("\n4. ", 1)[0]
    assert entry.index("Continue here only for `adaptive-dev`") < entry.index("3. Identify what the user asked")
    assert step.index(READING) < step.index("[representative check]") < step.index("references/discovery.md")
    for route in (step, raw("context/adaptive-dev.md")):
        assert READING in route
        assert_rule(route, "at the outset", "before defining success", "framing options", "first experiment")
        assert "specific action" in route
        assert_rule(route, "new or reopened design", "transfer or resume")
    assert_rule(raw("AGENTS.md"), "timing binds in both approaches", READING)
    assert_rule(raw("AGENTS.md"), "recommendations", "outside the project Steering requirement")
    assert_rule(raw("context/adaptive-dev.md"), "routine fixes", "settled design", "no full read")
    brief = _section(DELEGATION, "Brief")
    assert_rule(brief, "before splitting", "governing ID-free topic", "absolute path", "return conflicts")
    assert_rule(brief, "fresh designer", "whole project collection", "settled implementation", "unrelated aspiration")
