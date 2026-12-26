"""Settled decisions reach every agent, stay recommendations in Adaptive work and are kept once (SPEC-decision-context)."""

from __future__ import annotations

import re

import pytest
from distsupport.guidance import assert_rule
from spec_support.bundle_text import BUNDLE, raw, text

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
    assert_rule(find, "the ADRs they cite", "docs search", "--kind decision")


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
    assert_rule(brief, "leave out what cannot change the assignment", "without your opinion", "`moonshot`")
    example = brief.split("```text\n", 1)[1].split("```", 1)[0]
    assert re.findall(r"^(Goal|Purpose|Do not re-ask):", example, re.MULTILINE) == ["Goal", "Purpose", "Do not re-ask"]


@pytest.mark.contract("CAP-HARN-agent-guidance#recommended-in-adaptive-development")
def test_adaptive_development_gets_recommendations_and_no_further_limit() -> None:
    assert_rule(raw(CONTEXT), "in adaptive development these steps are recommendations", "one line can be enough")
    assert_rule(_section(DELEGATION, "Brief"), "recommended when", "purpose", DEPLOYED, "this is no further limit")
    assert_rule(
        raw("AGENTS.md"), "as a delegate", "in adaptive development", "are recommendations", "bind there as before"
    )
    limits = _section(DELEGATION, "Limits")
    assert re.findall(r"^(\d+)\.", limits, re.MULTILINE) == ["1", "2", "3", "4"]
    assert "settled" not in limits.lower() and "purpose" not in limits.lower()


@pytest.mark.contract("CAP-HARN-agent-guidance#explicit-orchestration-unchanged")
def test_explicit_orchestration_keeps_its_rules() -> None:
    assert_rule(
        raw(CONTEXT),
        "explicit `/orchestrate` keeps its own rules",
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
    for work in ("Proposal Planning", "`spec` Unit", "SDD `session`", "Adaptive"):
        assert_rule(keep, f"| {work} |", "ADR", "Intent")
    assert_rule(keep, "if the work is dropped", "carry its record to the base")
    for close in ("proposal-rejection", "depth-and-close"):
        assert_rule(raw(f"skills/spec/references/{close}.md"), "the user gave for later cases", "Intent record")


@pytest.mark.contract("CAP-DLV-delivery-workflows#a-session-has-no-unit-and-no-artifacts")
def test_both_session_texts_state_the_same_exception_for_a_lasting_answer() -> None:
    exception = re.compile(r"Lasting answer: when the user settles something for later cases, a .*? raises it\.")
    texts = [text(path).replace("`session` task", "session") for path in ("context/sdd.md", SESSION)]
    first, second = (exception.search(entry) for entry in texts)
    assert first and second and first[0] == second[0]
    for token in ("commit of its own", "add the ADR", "add or widen the Intent record", "supersedes an ADR or changes"):
        assert token in first[0]


@pytest.mark.contract("CAP-DLV-delivery-workflows#a-session-has-no-unit-and-no-artifacts")
def test_both_session_texts_state_the_same_lane_for_planned_rules_of_either_kind() -> None:
    lane = re.compile(r"Doc-first lane: with no production code change, a .*?(?= Lasting answer:)")
    texts = [text(path).replace("`session` task", "session") for path in ("context/sdd.md", SESSION)]
    first, second = (lane.search(entry) for entry in texts)
    assert first and second and first[0] == second[0]
    assert "`[planned]` rules of capability and invariant documents (`Replaces` replacements included)" in first[0]
    assert first[0].endswith("A planned rule in the `model` list of a model's manifest is excluded.")
