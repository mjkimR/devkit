"""Bugfix guidance confirms the cause before the fix, in both workflows and where ``fix-verify`` starts."""

from __future__ import annotations

import pytest
from distsupport.guidance import assert_rule
from spec_support.bundle_text import raw

WORKFLOWS = ("workflows/sdd-spec-bugfix.md", "workflows/sdd-session-bugfix.md")
CAPABILITY = "CAP-DLV-delivery-workflows"


@pytest.mark.parametrize("workflow", WORKFLOWS)
@pytest.mark.contract(f"{CAPABILITY}#cause-before-fix", f"{CAPABILITY}#fault-repaired-at-its-origin")
def test_both_bugfix_workflows_confirm_the_cause_before_the_fix(workflow: str) -> None:
    text = raw(workflow)
    assert_rule(
        text,
        "**Cause before fix.**",
        "before writing the fix",
        "runtime evidence",
        "should never exist",
        "fix what produces it instead of guarding against it",
        "revert",
        "refuted",
        "same fault elsewhere",
        "report the others",
        "cannot be confirmed",
        "what remains uncertain",
    )
    assert text.index("**Red before Green.**") < text.index("**Cause before fix.**")


def test_the_fix_stage_points_to_the_cause_rule() -> None:
    reference = raw("skills/spec-specify/references/bugfix.md")
    section = reference[reference.index("## Stage `fix-verify`") :]
    assert_rule(section, "before editing", "**Cause before fix**", "`Evidence contract`")
