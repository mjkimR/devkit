"""The ``development`` bundle's routing of decisions to the ``decision-writing`` admission criteria
(SPEC-writing-guidance-layers, ADR-layered-writing-guidance). The ``docs`` bundle's writing guidance is tested in
``devkit-docs``."""

from __future__ import annotations

from distsupport.guidance import assert_rule
from spec_support.bundle_text import raw


def test_planning_and_completion_route_decisions_by_the_admission_criteria() -> None:
    planning = raw("skills/spec/references/planning.md")
    assert_rule(planning, "new padr", "admission criteria", "planning decisions")
    # SPEC-proposal-scaffold-and-handoff-pointers: the scaffold leaves no materials/ for the worktree to inherit.
    assert_rule(planning, "`materials/`", "created with its first file")
    completion = raw("skills/spec/references/completion.md")
    assert_rule(
        completion,
        "lasting rules → capabilities, invariant documents or architecture with rfc 2119 keywords",
        "cites each restating id",
    )
    assert_rule(completion, "`decision-writing` admission criteria", "other choices → `plan.md`")
    assert "lasting policy → ADRs" not in completion
