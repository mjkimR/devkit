"""Bugfix guidance confirms the cause before the fix, in both workflows and where ``fix-verify`` starts."""

from __future__ import annotations

import pytest
from distsupport.guidance import assert_rule
from spec_support.bundle_text import raw

CAPABILITY = "CAP-DLV-delivery-workflows"


@pytest.mark.parametrize(
    ("workflow", "record"),
    [
        ("workflows/sdd-spec-bugfix.md", "in the Green envelope what remains uncertain"),
        ("workflows/sdd-session-bugfix.md", "in the report what remains uncertain"),
    ],
)
@pytest.mark.contract(
    f"{CAPABILITY}#cause-before-fix",
    f"{CAPABILITY}#fault-repaired-at-its-origin",
    f"{CAPABILITY}#refuted-changes-reverted",
    f"{CAPABILITY}#matching-faults-follow-scope",
)
def test_both_bugfix_workflows_confirm_the_cause_before_the_fix(workflow: str, record: str) -> None:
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
        "fix matches inside the task's scope and report the others",
        "cannot be confirmed",
        record,
    )
    assert text.index("**Red before Green.**") < text.index("**Cause before fix.**")


def test_the_fix_stage_points_to_the_cause_rule() -> None:
    reference = raw("skills/spec-specify/references/bugfix.md")
    section = reference[reference.index("## Stage `fix-verify`") :]
    assert_rule(section, "before editing", "**Cause before fix**", "`Evidence contract`")


@pytest.mark.parametrize(
    "route",
    [
        (
            "adjacent",
            "characterized scope",
            "contract",
            "stay unchanged",
            "(scope extension: <reason>)",
            "`Write boundaries`",
        ),
        ("characterized scope changes", "devkit workflow return --unit <dir> --to characterize"),
        ("contract change", "denied or not adjacent", "problem for the host"),
    ],
    ids=["extend", "characterize", "host"],
)
@pytest.mark.contract(f"{CAPABILITY}#fault-repaired-at-its-origin")
def test_the_fix_stage_routes_an_origin_outside_the_boundary(route: tuple[str, ...]) -> None:
    reference = raw("skills/spec-specify/references/bugfix.md")
    section = reference[reference.index("## Stage `fix-verify`") :]
    assert_rule(section, "should never exist", "origin lies outside", "`_Boundary:`", "never guard against the symptom")
    assert_rule(section, *route)


@pytest.mark.contract(f"{CAPABILITY}#matching-faults-follow-scope")
def test_a_matching_fault_does_not_extend_the_boundary() -> None:
    reference = raw("skills/spec-specify/references/bugfix.md")
    section = reference[reference.index("## Stage `fix-verify`") :]
    assert_rule(section, "same fault elsewhere", "report", "do not extend")
