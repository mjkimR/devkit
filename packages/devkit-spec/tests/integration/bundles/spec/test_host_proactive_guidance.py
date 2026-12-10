"""Host-proactive guidance: one acceptance-sequence owner and Host-answered questions (``SPEC-host-proactive-guidance``)."""

from __future__ import annotations

from distsupport.guidance import assert_rule
from spec_support.bundle_text import raw

REVIEW = "skills/spec-review-proposal/SKILL.md"
ORCHESTRATE = "skills/spec-orchestrate/SKILL.md"
WORKTREE = "skills/spec/references/worktree.md.jinja"
SIGNALS = "skills/spec-next/references/workflow-signals.md"
PROPOSAL = "workflows/sdd-proposal.md"
RECORDS = "skills/spec/references/worker-records.md"
OWNER_LINK = "spec-review-proposal/SKILL.md"


# AC-01
def test_review_proposal_owns_the_acceptance_landing_and_handoff_sequence() -> None:
    review = raw(REVIEW)
    assert "and run the acceptance, landing and handoff sequence" in review.split("---\n", 2)[1]
    assert_rule(review, "5. Land", "fresh processes", "steps 6-9 of the `spec-integrate` skill", "before any handoff")
    assert_rule(
        review, "6. Run `devkit spec proposal handoff", "once those checks pass", "a direct acceptance included"
    )
    assert "\n\nAfter composed acceptance lands" not in review
    assert review.rstrip().endswith("completed effects.")


# AC-01
def test_other_passages_link_the_owner_and_keep_their_own_facts() -> None:
    assert_rule(raw(ORCHESTRATE), "4. **Accept** Planning", OWNER_LINK)
    worktree = raw(WORKTREE)
    assert_rule(worktree, "`proposal` Development", OWNER_LINK, "reads `proposal-handoff` from the base")
    assert "SPEC_HANDOFF_COMMIT_REFUSED" in worktree
    assert "post-handoff link check" in worktree
    signals = raw(SIGNALS)
    assert_rule(signals, "`plan-accept` and `proposal-handoff`", OWNER_LINK)
    assert_rule(signals, "A decline", "--action decline")
    assert_rule(raw(PROPOSAL), "**Handoff** has no exit check", "`spec-review-proposal` skill")


# AC-02
def test_handoff_bullet_names_the_planning_merge_as_an_acceptance_effect() -> None:
    proposal = raw(PROPOSAL)
    assert "Merge the Planning branch" not in proposal
    assert_rule(proposal, "**Handoff**", "Acceptance merges the Planning branch", "a direct acceptance has none")


# AC-03
def test_host_answers_questions_its_authority_settles_and_escalates_the_rest() -> None:
    records = raw(RECORDS)
    assert_rule(
        records,
        "answer a delegated worker's question yourself (`by: host`)",
        "stated drivers",
        "settled decisions",
        "agreed goal, scope, contract and acceptance criteria",
    )
    assert_rule(
        records,
        "Put to the user every other question",
        "`Direction tradeoff:`",
        "`Decision needed:`",
        "approval-boundary decision",
        "preference or knowledge the records do not hold",
        "When in doubt, ask.",
    )
    assert_rule(records, "same `answer` envelope as the user's")
    assert_rule(raw("skills/spec-delegate/references/worker.md"), "Answer each question your held authority settles")
    assert_rule(raw("skills/spec/references/planning.md"), "4. Collect every question", "for the Host to answer or ask")


# AC-04
def test_host_answers_are_shown_at_the_gate_and_in_the_final_report() -> None:
    assert_rule(raw(PROPOSAL), "decisions made in this Planning", "the Host answered marked `by: host`")
    assert_rule(
        raw("skills/spec/references/envelope.md"),
        "each question the Host answered (`by: host`)",
        "under `auto`, the Planning ones",
    )


# AC-05
def test_orchestrating_host_may_run_planning_in_direct_mode() -> None:
    orchestrate = raw(ORCHESTRATE)
    assert "retain inline Planning" not in orchestrate
    assert_rule(orchestrate, "inline Planning of `session` and `spec` tasks", "intent agreement")
    assert_rule(orchestrate, "one proposal's Planning yourself", "choose `direct` mode for that activity")


# AC-06
def test_direct_mode_records_and_question_context_are_stated_once() -> None:
    records = raw(RECORDS)
    assert_rule(
        records,
        "In `direct` mode this is your one `worker` envelope per run",
        "no exemption",
        "only for a recorded question",
    )
    assert_rule(records, "`context` (briefly, what the answer decides and what it rests on")
    assert "for a reader who has not seen the work" not in records
