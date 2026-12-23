"""`spec` intake runs one bounded playbook search and offers at most one confirmed playbook (SPEC-spec-playbook-discovery).

These tests pin the wording the agent applies; whether the agent's selection keeps the offer rare is shown by the
Unit's recorded manual run, not here (``ADR-spec-intake-playbook-discovery``).
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest
from distsupport.guidance import assert_rule
from spec_support.bundle_text import BUNDLE, raw, text

SKILL = "skills/spec/SKILL.md"
REFERENCE = "skills/spec/references/playbooks.md"
PLAYBOOKS = [
    BUNDLE / "playbooks/brownfield-adoption/SKILL.md",
    BUNDLE / "playbooks/feedback-hygiene/SKILL.md",
    BUNDLE / "playbooks/adr-consolidation/SKILL.md",
    BUNDLE / "playbooks/feedback-consolidation/SKILL.md",
]


def _intake_step() -> str:
    skill = raw(SKILL)
    start = skill.index("1. **Playbook discovery at intake**")
    return skill[start : skill.index("2. Classify per the constitution", start)]


# AC-01
@pytest.mark.contract("CAP-HARN-agent-guidance#playbooks-offered-at-intake-writing-ones-wait")
def test_intake_runs_one_bounded_search_before_classification() -> None:
    skill = text(SKILL)
    step = _intake_step()
    assert skill.index("1. **Playbook discovery at intake**") < skill.index("2. Classify per the constitution")
    assert_rule(step, "playbook discovery at intake", "before classification", "before any unit")
    assert_rule(step, "intake is", "`/spec <intent>`", "user's own message", "outside the agreed scope")
    assert_rule(step, "no message from another agent", "host payload", "worker turn", "no hook", "is intake")
    assert_rule(step, "run one", '`devkit playbook search "<english query>" --limit 3 --max-bytes 4096`', "per intake")
    assert_rule(step, "canonical artifact nouns", "adr", "living spec", "release", "paraphrase")
    assert_rule(step, "no automatic refinement")
    assert_rule(step, "query in english", "requested operation", "on its artifact")
    assert_rule(step, "without qualifiers", "only name the subject")
    assert "Do not search or route to playbooks" not in skill


# AC-02
@pytest.mark.contract("CAP-HARN-agent-guidance#playbooks-offered-at-intake-writing-ones-wait")
def test_skip_table_conversation_stops_and_not_skipped_cases() -> None:
    step = _intake_step()
    for row in (
        ("| continuation", "existing proposal or unit"),
        ("| a follow-up", "same task"),
        ("| invoked playbook id or alias", "configured exact-id schedule", "confirmed offer", "exact lookup"),
        ("| execution inside a selected playbook", "no nested search"),
        ("| an information-only question", "no change and no operation"),
    ):
        assert_rule(step, *row)
    assert_rule(step, "task kind", "planning depth", "never exempt")
    assert_rule(step, "skip every later intake", "not to use playbooks")
    assert_rule(step, "never offer a candidate", "declined", "same conversation", "reworded")
    assert_rule(step, "not skipped", "new request", "earlier work finished")
    assert_rule(step, "not skipped", "how to perform an operation")


# AC-03
def test_selection_rule_offers_operations_never_topics() -> None:
    step = _intake_step()
    assert_rule(step, "scores never decide")
    for condition in ("**operation, not topic**", "**primary operation**", "**scope fits**", "**one line**"):
        assert condition in step, condition
    assert_rule(step, "topic match", "never offered", '"feedback quick fixes" never offers `feedback-hygiene`')
    assert_rule(step, "at most one offer line", "per intake")


# AC-04
@pytest.mark.contract("CAP-HARN-agent-guidance#playbooks-offered-at-intake-writing-ones-wait")
def test_confirm_first_offer_silent_no_match_and_recorded_selection() -> None:
    step = _intake_step()
    reference = raw(REFERENCE)
    assert_rule(step, "run nothing from the offer before confirmation")
    assert_rule(step, "otherwise end the intake reply with the offer", "wait for the answer",
                "before creating a unit, a branch or an edit")  # fmt: skip
    assert_rule(step, "no match", "silently", "no question", "no draft offer")
    for code in ("NOT_SYNCHRONIZED", "CONFIG_LOCAL_RENDER_STALE", "ARGUMENT_INVALID", "SEARCH_EXTRA_MISSING"):
        assert code in step, code
    assert_rule(step, "lock timeout", "counts as no match", "never run its remediation")
    assert_rule(reference, "record the canonical playbook id", "`spec.md` or the proposal's Planning decisions")
    assert_rule(reference, "confirmation as explicit invocation", "this task only", "one-line guard")


@pytest.mark.contract("CAP-HARN-agent-guidance#playbooks-offered-at-intake-writing-ones-wait")
def test_a_read_only_candidate_is_named_and_the_task_continues() -> None:
    step = _intake_step()
    assert_rule(step, "name a passing candidate", "step 2's classification statement")
    assert_rule(
        step, "if the candidate's `description` states that it is read-only", "continue the task after that line"
    )
    read_only = step.index("states that it is read-only")
    assert read_only < step.index("Otherwise end the intake reply with the offer")
    assert "End the intake reply with the offer and wait" not in step


# AC-05
def test_exact_invocation_bypasses_intake_search_and_uses_the_effective_procedure() -> None:
    step = _intake_step()
    assert_rule(step, "on a match read [playbooks](references/playbooks.md)")
    assert_rule(step, "[exact lookup](references/playbooks.md)", "before step 2", "even on a follow-up")
    assert step.count("devkit playbook search") == 1
    reference = raw(REFERENCE)
    assert_rule(reference, "invoked id or alias", "scheduled", "confirmed offer", "devkit playbook get")
    assert_rule(reference, "lookup fails", "stop", "never substitute a ranked result", "PLAYBOOK_ALIAS_AMBIGUOUS")
    assert_rule(reference, "bundle", "canonical `id`", "context.required", "context.argv", "if false", "skip")
    assert_rule(reference, "returned `body`", "parent of `source.path`")
    assert_rule(reference, "prerequisites", "unavailable", "stop", "user's decision")
    assert_rule(reference, "before execution", "classify", "depth and scope", "never lower")
    assert_rule(reference, "workflow gates", "permissions", "constraints", "no future gated approval")
    assert_rule(reference, "follow the procedure", "completion conditions", "no nested playbook search")
    assert "path the search returned" not in reference
    assert reference.index("playbook get") < reference.index("Check prerequisites") < reference.index("classify")
    assert not (BUNDLE / "skills/spec-playbook").exists()
    assert "spec-playbook" not in raw("bundle.toml")


def test_questions_remediation_and_explicit_discovery_do_not_trigger_intake_search() -> None:
    step = _intake_step()
    skipped = step[step.index("Skip intake search") : step.index("Not skipped")]
    assert_rule(skipped, "rule remediation", "prescribed lookup or search", "without execution")
    assert_rule(skipped, "questions about an id", "never", "invocation")
    assert_rule(skipped, "explicit `devkit-playbook` discovery", "follow that skill")
    assert_rule(raw(REFERENCE), "retrieval grants no execution authority", "id question", "remediation")


# AC-07
@pytest.mark.parametrize("path", PLAYBOOKS, ids=lambda path: path.stem if path.stem != "SKILL" else path.parent.name)
def test_playbook_entry_reads_invoked_or_confirmed(path: Path) -> None:
    body = " ".join(path.read_text("utf-8").split())
    assert "invoked or confirmed" in body
    assert "only on explicit invocation through `devkit-playbook`" not in body
    assert len(re.findall(r"invoke[sd] or confirm(?:s|ed)", body)) == 1, "one guard line per playbook"


@pytest.mark.parametrize(
    ("playbook", "former"),
    [("adr-consolidation", "adr-compaction"), ("feedback-consolidation", "feedback-compaction")],
)
def test_renamed_playbooks_keep_their_former_id_as_alias(playbook: str, former: str) -> None:
    """The record-merging playbooks were renamed from compaction; the old asset ID resolves through aliases."""
    head = raw(f"playbooks/{playbook}/SKILL.md").split("---")[1]
    assert f"name: {playbook}" in head
    assert f"aliases:\n  - {former}\n" in head


def test_adr_consolidation_confirmation_authorizes_deletions_at_session_depth() -> None:
    body = raw("playbooks/adr-consolidation/SKILL.md")
    assert_rule(body, "only when", "invoked or confirmed", "authorizes", "adr deletions", "`session` depth")


def test_adr_consolidation_groups_by_topic_and_handles_crossing_supersessions() -> None:
    body = raw("playbooks/adr-consolidation/SKILL.md")
    assert_rule(body, "group adrs by topic", "two or more members")
    assert_rule(body, "wholly superseded adr", "group of its superseder")
    assert_rule(body, "partial supersession", "may cross groups")
    assert_rule(body, "crossing pair", "leaves out the replaced clauses", "cites the target's replacement id")
    assert_rule(
        body, "no `supersedes` unless", "partially superseded an adr kept outside the run", "references/kept-adrs.md"
    )
    kept = raw("playbooks/adr-consolidation/references/kept-adrs.md")
    assert_rule(kept, "add `supersedes`", "only for an adr kept outside the run", "partially superseded")
    assert "supersession closure" not in body


# AC-08
@pytest.mark.contract("CAP-HARN-agent-guidance#one-pointer-in-agents-md")
def test_one_line_pointer_routes_to_sdd_intake() -> None:
    pointer = raw("guidance/development-pointer.md")
    assert len(pointer.strip().splitlines()) == 1
    assert len(pointer.encode()) <= 300
    assert_rule(pointer, "config task-approach", "`/spec`", "get-context development")
    assert_rule(raw("AGENTS.md"), "context/sdd.md", "each new task intake", "intake step first")
