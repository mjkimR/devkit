"""Reviews compare a change with the human decision behind it, cheaply and without new questions (SPEC-decision-review)."""

from __future__ import annotations

import re

import pytest
from distsupport.guidance import assert_rule
from spec_support.bundle_text import BUNDLE, raw

CONTEXT = "context/settled-decisions.md"
LINK = ('"Check a change"', f"`.devkit/managed/development/{CONTEXT}`")
CHALLENGER = "roles/challenger.md"
REVIEW = "skills/spec-review/SKILL.md"
PLANNING = "skills/spec/references/planning.md"
TIERS = "skills/adaptive-dev/references/tiers.md"
DELEGATION = "skills/adaptive-dev/references/delegation.md"
WORKFLOWS = "CAP-DLV-delivery-workflows"
EFFECTS = "newly requires, forbids, allows or stops delivering"
REPOSITORY_ID = re.compile(r"\b(?:ADR|PADR|CAP|UC|UX|ARCH|SPEC|PROP|MS|MAT|FB)-[A-Za-z0-9]")


def _section(relative: str, heading: str) -> str:
    return raw(relative).split(f"\n## {heading}\n", 1)[1].split("\n## ", 1)[0]


def _check() -> str:
    return _section(CONTEXT, "Check a change")


# AC-03, AC-04, AC-06
@pytest.mark.parametrize("reader", (CHALLENGER, REVIEW, PLANNING, TIERS))
def test_a_reader_names_the_shipped_section(reader: str) -> None:
    assert (BUNDLE / CONTEXT).is_file()
    assert_rule(raw(reader), *LINK)


# AC-01
@pytest.mark.contract(f"{WORKFLOWS}#change-compared-with-the-human-decision")
def test_the_section_compares_the_whole_change_with_the_decision_at_its_source() -> None:
    check = _check()
    assert_rule(check, "for each person or agent", EFFECTS)
    assert_rule(check, "human decisions behind these effects", '"Find what bears on the work"', "beyond your brief")
    assert_rule(
        check,
        "at its source",
        "last decision in force",
        "previous version",
        "current rule text",
        "only a gate policy accepted",
        "are not the decision",
    )
    assert_rule(
        check, "state after the whole change", "unchanged lines included", "also if the change serves its purpose"
    )
    assert not REPOSITORY_ID.search(check)


# AC-02
@pytest.mark.contract(f"{WORKFLOWS}#change-compared-with-the-human-decision")
def test_an_ordinary_change_ends_the_comparison_early() -> None:
    assert_rule(_check(), EFFECTS, "if the list is empty, stop here")
    assert_rule(
        _check(),
        "a rule text that settles the matter does not end the lookup",
        "if the decision is missing",
        "check paged decision metadata",
    )
    assert_rule(_check(), "ordinary choice and no finding", "if no effect has one, stop here")


# AC-03
@pytest.mark.contract(f"{WORKFLOWS}#change-compared-with-the-human-decision")
def test_plan_and_result_reviews_start_from_the_effects() -> None:
    assert_rule(raw(CHALLENGER), "4. **contract conflicts**", "start from the effects", EFFECTS, "break no must")
    step = raw(REVIEW).split("### Step 2", 1)[1].split("### Step 3", 1)[0]
    assert_rule(step, "every review", "self-review included", "`session` task reviews items 1 and 6 only")
    assert_rule(step, "6. if the change", EFFECTS, "a rule text that agrees with the result does not settle it", *LINK)


# AC-04
@pytest.mark.contract(f"{WORKFLOWS}#review-fixes-compared-too")
def test_the_author_compares_the_finished_proposal_and_each_fix() -> None:
    assert_rule(raw(PLANNING), "at every effort, compare the finished proposal", "purpose", *LINK, "fix each departure")
    assert_rule(raw(REVIEW), "after fixes, compare each fix as step 2 item 6 says", "envelope reverify")


# AC-05
@pytest.mark.contract(f"{WORKFLOWS}#drift-repaired-without-a-question")
def test_drift_is_repaired_without_a_question() -> None:
    assert_rule(
        _check(),
        "restores what the change would lose inside the agreed scope, without a question",
        "landed earlier outside that scope becomes a follow-up record, also without a question",
        "ask the user only if the decision cannot be kept, should itself change, or it stays open which decision holds",
    )


# AC-06
@pytest.mark.contract("CAP-DLV-adaptive-development#change-compared-with-the-human-decision")
def test_adaptive_development_gets_a_good_default_and_no_limit() -> None:
    must, defaults = raw(TIERS).split("\n## Failure", 1)[0].split("\nGood defaults:\n", 1)
    assert_rule(defaults, EFFECTS, "combined result", *LINK)
    assert "Check a change" not in must
    limits = _section(DELEGATION, "Limits")
    assert re.findall(r"^(\d+)\.", limits, re.MULTILINE) == ["1", "2", "3", "4", "5"]
    assert_rule(limits, "if you set direction", "project Steering", "before defining success")
    assert "Check a change" not in limits


@pytest.mark.contract("CAP-HARN-agent-guidance#review-of-exclusions")
def test_review_reaches_exclusions_before_the_unchanged_effect_exit() -> None:
    for reader in (raw(CHALLENGER), raw(REVIEW).split("### Step 2", 1)[1].split("### Step 3", 1)[0]):
        assert_rule(reader, "rule-based exclusions", "even when behavior stays unchanged", *LINK)
    before_exit = _check().split("If the list is empty, stop here", 1)[0]
    assert_rule(before_exit, "review fixes", "before either early exit", "Assess an alternative", "originals")
    assert_rule(before_exit, "bare veto", "lost protection", "missing execution limit", "premature adoption")
    assert_rule(before_exit, "retain the design", "reversible change", "conditional revision", "declared transition")
    assert not REPOSITORY_ID.search(_section(CONTEXT, "Assess an alternative"))
