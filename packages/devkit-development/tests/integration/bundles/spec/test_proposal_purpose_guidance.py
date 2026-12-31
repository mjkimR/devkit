"""The guidance states, keeps and shows a proposal's purpose (``SPEC-proposal-purpose``): the phrases an agent acts on.

``skills/spec/references/proposals-catalog.md`` owns the paragraph; the other references name when it is used.
"""

from __future__ import annotations

import pytest
from distsupport.guidance import assert_rule
from spec_support.bundle_text import raw

PLANNING = "CAP-DLV-proposal-planning"
LINK = "(proposals-catalog.md#purpose)"


def _purpose() -> str:
    return raw("skills/spec/references/proposals-catalog.md").split("### Purpose\n", 1)[1].split("\n### ", 1)[0]


@pytest.mark.contract(f"{PLANNING}#purpose-first", f"{PLANNING}#assumed-purpose")
def test_the_author_writes_the_purpose_from_the_request_and_marks_inferences() -> None:
    purpose = _purpose()
    assert_rule(purpose, "from the request before the rest of the draft", "better off", "improves", "miss the point")
    assert_rule(purpose, "did not state or confirm", "`Assumed:`", "unmarked text is the requester's")


# AC-08
@pytest.mark.contract(f"{PLANNING}#purpose-shown-at-creation")
def test_showing_a_new_purpose_waits_for_no_reply() -> None:
    assert_rule(_purpose(), "report a new draft", "show its purpose", "no confirmation", "do not wait")


# AC-03
@pytest.mark.contract(f"{PLANNING}#missing-purpose", f"{PLANNING}#purpose-change")
def test_planning_supplies_a_missing_purpose_and_never_changes_one_silently() -> None:
    planning = raw("skills/spec/references/planning.md")
    assert_rule(_purpose(), "no purpose", "first planning turn", "before a direct acceptance", "task request")
    assert_rule(planning, "has no purpose", LINK, "only if two readings would lead to different designs")
    assert_rule(planning, "keep the current purpose", "ask the user", "the old one, the new one and the reason")


# AC-04
@pytest.mark.contract(f"{PLANNING}#purpose-compared-before-the-turn-ends")
def test_planning_compares_the_proposal_with_its_purpose_at_every_effort() -> None:
    planning = raw("skills/spec/references/planning.md")
    assert_rule(planning, "before the final work commit", "at every effort", "compare the finished proposal", "purpose")
    before_questions, _ = planning.split("\n4. Collect every question", 1)
    assert_rule(before_questions, "caller could lack", "one acceptance scenario", "first useful result")
    assert_rule(before_questions, "where", "obtain", "unproven", "routine fallback")
    assert_rule(before_questions, "after a fix", "original", "case the fix addressed")


# AC-07
@pytest.mark.contract(f"{PLANNING}#purpose-shown-at-acceptance")
def test_both_acceptances_show_the_purpose_with_its_marks() -> None:
    assert_rule(_purpose(), "for acceptance", "user's acceptance confirms the marks shown", "by policy confirms none")
    assert_rule(raw("skills/spec-review-proposal/SKILL.md"), "present the [purpose]", "`Assumed:` marks")
    direct = raw("skills/spec/references/backlog.md").split("## Direct acceptance", 1)[1].split("\n## ", 1)[0]
    assert_rule(direct, "has no purpose", LINK, "commit it")
    assert_rule(direct, "present the purpose", "`Assumed:` marks")


# AC-05
@pytest.mark.contract("CAP-DLV-backlog-and-milestones#milestone-goal-as-a-cross-check")
def test_a_milestone_goal_reveals_a_conflict_and_judges_no_option() -> None:
    backlog = raw("skills/spec/references/backlog.md")
    assert_rule(backlog, "binds nothing", "never against the milestone's goal, exit condition or non-goals")
    assert_rule(backlog, "read the goal only to notice", "points another way", "asks the user otherwise")


# AC-02
@pytest.mark.contract("CAP-DLV-delivery-workflows#purpose-kept-in-the-spec")
def test_spec_specify_keeps_the_purpose_at_the_start() -> None:
    assert_rule(
        raw("skills/spec-specify/SKILL.md"),
        "`**Purpose.**` paragraph",
        "if the bundle already exists",
        "keep that meaning at the start of the problem statement",
        "`Assumed:` mark the user has not confirmed",
        "`by: user` confirms the marks",
    )
