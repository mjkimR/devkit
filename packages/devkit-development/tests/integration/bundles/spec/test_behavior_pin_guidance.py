"""Planning a behavior-preserving change names the tests that pin the current behavior first."""

from __future__ import annotations

from distsupport.guidance import assert_rule
from spec_support.bundle_text import raw


def test_a_behavior_preserving_plan_pins_the_current_behavior_first() -> None:
    assert_rule(
        raw("skills/spec-plan/SKILL.md"),
        "behavior-preserving change",
        "name the tests that pin the current behavior",
        "plan writing any missing ones in a task completed before the change",
        "type checks and lint do not pin behavior",
    )


def test_pinning_tests_are_a_task_before_the_change() -> None:
    assert_rule(
        raw("skills/spec-tasks/SKILL.md"),
        "lacks tests that pin the current behavior",
        "a task of their own",
        "completed before the change",
    )
