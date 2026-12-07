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
        "in your rule drafts only",
    )
    assert_rule(planning, "problem for the Host to refresh the branch", "dependency still in Planning (step 3)")


def test_planning_writes_rule_drafts_in_the_blueprint_and_no_capability_file() -> None:
    """SPEC-decouple-planned-rule-markers AC-09: rule drafts in ``target-docs.md``, every changed file in ``targets``
    and no write outside the proposal directory."""
    planning = raw(PLANNING)
    assert_rule(
        planning,
        "rule draft",
        "in `target-docs.md`",
        "`replaces **<current name>**.`",
        "every living spec file the proposal changes in `target-docs.md` `targets`",
        "change no file outside the proposal directory except a new follow-up draft proposal",
    )
    assert "[planned: PROP-<slug>]`, and list" not in planning
    assert_rule(planning, "return it", "the return changes no capability file", "legacy `[planned: prop-<slug>]`")


def test_a_legacy_planning_branch_moves_its_planned_rules_into_the_blueprint() -> None:
    """SPEC-decouple-planned-rule-markers AC-09 and the migration turn: legacy rules move into drafts, their files
    are restored to the merge base, and the payload and inspection scope name those files for that turn."""
    assert_rule(
        raw(PLANNING),
        "legacy `[planned: prop-<slug>]` rules",
        "rule draft in `target-docs.md`",
        "merge base",
        "first turn after the refresh",
        "explicit write scope beside the proposal directory",
        "`devkit spec worker inspect` runs with `--scope` naming both",
    )
    assert_rule(
        raw("skills/spec-delegate/references/payload.md"),
        "`planning-worker`",
        "the proposal directory as write scope",
        "legacy `[planned: prop-<slug>]`",
        "`--scope` naming both",
    )
    assert "the capability files of its `targets` as write scope" not in raw(
        "skills/spec-delegate/references/payload.md"
    )
