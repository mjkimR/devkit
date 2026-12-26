"""Plan completeness at final review: commitments before handoffs, handoff entries as claims, the purpose test.

``skills/spec-review/SKILL.md`` Step 2 owns the procedure; ``roles/code-reviewer.md`` names the inputs and their
order; ``skills/spec/references/review-loop.md`` section 3 grades omissions (``SPEC-review-plan-completeness``).
"""

from __future__ import annotations

import re

import pytest
from distsupport.guidance import assert_rule
from spec_support.bundle_text import raw

REVIEW = "skills/spec-review/SKILL.md"
LOOP = "skills/spec/references/review-loop.md"
LENS = "skills/spec/references/lens-fan-out.md"
FEATURE = "workflows/sdd-spec-feature.md"
WORKFLOWS = "CAP-DLV-delivery-workflows"


def _step_two() -> str:
    review = raw(REVIEW)
    start = review.index("### Step 2: Acceptance criteria and plan completeness")
    return review[start : review.index("### Step 3", start)]


def _code_review_cell(level: str) -> str:
    match = re.search(rf"^\| `{level}` \|([^|]*)\|", raw(LOOP), re.MULTILINE)
    assert match, level
    return match.group(1)


# AC-01
@pytest.mark.contract(f"{WORKFLOWS}#plan-commitments-verified-at-final-review")
def test_step_two_verifies_pre_implementation_commitments_at_every_review() -> None:
    step = _step_two()
    assert_rule(step, "every review at `review-refine`", "`low`-effort self-review included")
    assert_rule(step, "`plan.md` and `tasks.md`", "`session` task reviews items 1 and 6 only")
    assert_rule(step, "every `[ac-nn]` scenario", "edge and error cases", "red and green envelopes")
    assert_rule(
        step,
        "before reading `## wave handoffs`",
        "checked tasks",
        "before implementation started",
        "first wave's recorded starting head",
        "last commit before the first change outside the unit directory",
        "deviation to verify, not a new commitment",
    )
    assert_rule(
        step,
        "delivered in the diff",
        "`plan.md`",
        "wave handoff's item 2",
        "envelope's `assumptions`",
    )
    assert 'severity: "P2"' in raw(REVIEW)


# AC-01
@pytest.mark.contract(f"{WORKFLOWS}#handoff-entries-are-claims")
def test_handoff_entries_are_claims_to_verify() -> None:
    assert_rule(
        _step_two(), "items 2, 4 and 5", "every `## wave handoffs` attempt", "claims to verify", "never as evidence"
    )


# AC-01, AC-03
@pytest.mark.contract(f"{WORKFLOWS}#an-omission-quotes-its-purpose")
def test_an_omission_quotes_its_purpose_or_stays_at_most_p3() -> None:
    assert_rule(
        _step_two(),
        "purpose test",
        "never the commitment's own aim",
        "still met by other means",
        "in-intent implementation choice",
        "quoting the purpose it leaves unmet",
        "deferral still carried at final review needs no quoted purpose",
    )
    assert_rule(
        _step_two(), "in-intent implementation choice", "development runs on the agreed intent", "`sdd-spec-feature`"
    )
    p2 = _code_review_cell("P2")
    assert "omission whose purpose the finding quotes is unmet" in p2
    assert "deferral still carried at final review with no disposing record, with or without a quoted purpose" in p2
    p3 = _code_review_cell("P3")
    assert "in-intent change to a `plan.md` commitment with no recorded reason" in p3
    assert "omission, other than a carried deferral, for which no purpose can be quoted" in p3


# AC-02
def test_the_code_reviewer_lists_commitments_before_reading_handoffs() -> None:
    assert_rule(
        raw("roles/code-reviewer.md"),
        "`plan.md` and `tasks.md`",
        "before you read `## wave handoffs`",
        "claims to verify",
        "never evidence",
    )


# AC-05
def test_the_contract_lens_covers_plan_commitments_without_a_threshold() -> None:
    lens = raw(LENS)
    assert_rule(lens, "| `code-reviewer` |", "`contract`: `spec-review` steps 1-2", "plan commitments")
    assert_rule(lens, "no size or scope threshold")


# AC-06
def test_a_wave_handoff_is_a_recorded_reason_location() -> None:
    assert_rule(
        raw(FEATURE),
        "records the reason",
        "in `plan.md`, a wave handoff's item 2, an envelope's assumptions or the final report",
    )


# SPEC-proposal-purpose AC-04
@pytest.mark.contract(f"{WORKFLOWS}#result-compared-with-the-purpose")
def test_the_final_review_compares_the_result_with_the_purpose() -> None:
    assert_rule(
        _step_two(),
        "carries a `**purpose.**` paragraph",
        "delivered result as a whole",
        "meets every criterion and misses the purpose",
    )
    assert "a result that meets every criterion and misses the purpose its spec carries" in _code_review_cell("P2")
    assert_rule(raw(LOOP), "only these records dispose of", "a result that misses its purpose", "waive its `p2`")
