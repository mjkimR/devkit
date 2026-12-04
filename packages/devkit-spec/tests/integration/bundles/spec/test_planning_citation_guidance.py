"""Planning records a finding decision no question carried and cites a dependency still in Planning (AC-01, AC-02
of ``SPEC-planning-citation-guidance``)."""

from __future__ import annotations

from distsupport.guidance import assert_rule
from spec_support.bundle_text import raw

PLANNING = "skills/spec/references/planning.md"


# AC-01
def test_a_finding_decision_no_question_carried_has_no_answer_envelope() -> None:
    planning = raw(PLANNING)
    assert_rule(
        planning,
        "`Decision needed:` finding that no worker question carried",
        "no `answer` envelope",
        "summary of the `reverify` that resolves the finding",
        "next `worker` summary",
    )
    assert_rule(planning, "after folding a `challenger` round", "the user's decision fully settles them as in step 2")


# AC-02
def test_a_dependency_still_in_planning_is_cited_by_proposal_id_and_description() -> None:
    planning = raw(PLANNING)
    assert_rule(
        planning,
        "PADR on a `depends_on` proposal's own `plan-<slug>` branch",
        "`PROP-<slug>` ID with a short description of the decision",
        "not the PADR ID",
        "until that proposal hands off",
        "rewrites `PROP-<slug>` to `SPEC-<slug>`",
    )
    assert_rule(planning, "problem for the Host to refresh the branch", "dependency still in Planning (step 3)")
