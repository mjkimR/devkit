"""Planning records a finding decision no question carried and cites a dependency still in Planning (AC-01, AC-02
of ``SPEC-planning-citation-guidance``)."""

from __future__ import annotations

import pytest
from distsupport.guidance import assert_rule
from spec_support.bundle_text import raw

PLANNING = "skills/spec/references/planning.md"
AXES = "skills/spec/references/direction-axes.md"
RECORDS = "skills/spec/references/worker-records.md"
WORKER = "subagents/planning-worker.md"
DELEGATE = "skills/spec-delegate/SKILL.md"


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
        "each rule of a capability or invariant document",
        "rule draft (`capability-writing`, `invariant-writing`)",
        "in `target-docs.md`",
        "`replaces **<current name>**.`",
        "every living spec file the proposal changes in `target-docs.md` `targets`",
        "change no file outside the proposal directory except a new follow-up draft proposal",
    )
    assert "[planned: PROP-<slug>]`, and list" not in planning
    assert_rule(
        planning,
        "return it",
        "the return changes no capability or invariant document",
        "legacy `[planned: prop-<slug>]`",
    )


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


# SPEC-challenger-and-planning-direction-balance AC-02
def test_one_reference_owns_the_axes_the_evidence_rule_and_better() -> None:
    axes = raw(AXES)
    assert_rule(axes, "**structural coherence and retired complexity**")
    assert_rule(axes, "**reversibility and lock-in cost**")
    assert_rule(axes, "**recurring cost against immediate cost**")
    assert_rule(axes, "evidence observable now", "the cheaper option itself creates or keeps the later cost")
    for item in (
        "a repeated patch",
        "a recorded pending requirement or `[planned]` rule",
        "a documented recurring cost",
        "a second statement of one fact or rule that the cheaper option itself creates",
        "cannot be undone locally: a release, a persisted-data migration, deletion of user data, a contract with "
        "external consumers",
    ):
        assert_rule(axes, item)
    assert_rule(axes, "touching a document contract or an accepted decision alone", "no evidence")
    assert_rule(axes, "arguments for more scope and against a minimal change alike", "unbacked complexity")
    assert_rule(
        axes, "better when", "meets the goal, a success outcome or a settled decision better", "wins on an axis"
    )
    assert_rule(axes, "fails no agreed acceptance criterion", "neither the smaller nor the larger change")
    assert_rule(raw("skills/spec/SKILL.md"), "[direction axes](references/direction-axes.md)")


# SPEC-challenger-and-planning-direction-balance AC-05
@pytest.mark.contract("CAP-DLV-proposal-planning#divergence-routing")
def test_divergence_routing_defines_better_by_the_direction_axes() -> None:
    planning = raw(PLANNING)
    assert "genuinely better" not in planning
    assert_rule(planning, "rule-forced", "better ([direction axes](direction-axes.md)) but blocked by a rule")
    assert_rule(planning, "better and blocked by no rule", "planning decision", "unless the tradeoff question")


# SPEC-challenger-and-planning-direction-balance AC-05
@pytest.mark.contract(
    "CAP-DLV-proposal-planning#direction-tradeoff-question", "CAP-DLV-proposal-planning#ranked-tradeoff-decision"
)
def test_an_unranked_direction_tradeoff_goes_to_the_user_and_a_ranked_one_is_recorded() -> None:
    planning = raw(PLANNING)
    tradeoff = (
        "two viable options that no rule forces or blocks",
        "cheaper now is worse on a direction axis with evidence",
    )
    assert_rule(planning, *tradeoff, "stated drivers or the user's settled decisions rank them", "deciding driver")
    assert_rule(
        planning,
        *tradeoff,
        "step 4 round",
        "`direction tradeoff: <subject>`",
        "immediate cost, later cost, reversibility and affected rules",
        "one recommendation",
        "only the user answers it",
    )


# SPEC-challenger-and-planning-direction-balance AC-05
@pytest.mark.contract("CAP-DLV-proposal-planning#minimal-and-target-options")
def test_planning_compares_its_own_minimal_and_target_options() -> None:
    assert_rule(
        raw(PLANNING),
        "compare options at `high`, or run without `moonshot-designer` at `medium` or `high`",
        "direction axis is at stake with evidence",
        "the minimal change and the target-structure option",
        "labelled as yours, never as `moonshot-designer` designs",
    )


# SPEC-challenger-and-planning-direction-balance AC-06
@pytest.mark.contract("CAP-DLV-proposal-planning#direction-tradeoff-question")
def test_only_the_user_answers_a_direction_tradeoff_question() -> None:
    answers = raw(RECORDS).split("## 2. Answers", 1)[1].split("\n## ", 1)[0]
    assert_rule(
        answers,
        "only the user answers a question titled `direction tradeoff:`",
        "`by: user`",
        "except the `choice: null` closures of a return to backlog for decomposition",
        "of a question a re-plan supersedes (`by: host`)",
        "holds `plan-accept`",
        'also under `plan-accept = "auto"`',
    )


# SPEC-lighter-spec-pipeline AC-06
@pytest.mark.contract("CAP-DLV-proposal-planning#moonshot-by-judgment")
def test_moonshot_runs_by_judgment_when_the_direction_is_open_or_on_request() -> None:
    planning, worker, delegate = raw(PLANNING), raw(WORKER), raw(DELEGATE)
    assert_rule(
        planning,
        "`medium` or `high` effort",
        "`moonshot-designer`",
        "own judgment",
        "direction is open",
        "when the user asks",
        "missing or `unsupported`",
        "`worker` summary",
    )
    assert_rule(planning, "`low` turn runs questions only")
    assert_rule(
        worker, "`moonshot-designer`", "own judgment", "direction is open", "when the user asks", "`worker` summary"
    )
    assert_rule(
        delegate, "`moonshot-designer`", "own judgment", "direction is open", "user's request", "`worker` summary"
    )
    for text in (planning, worker, delegate):
        assert "`kit-moonshot`" not in text
        flat = " ".join(text.split()).lower()
        assert "on the first turn at `medium` or `high` effort, spawn" not in flat
        assert "on the first turn, start `moonshot-designer`" not in flat
        assert "skip it only with a one-line reason" not in flat
        assert "a skip is a one-line reason" not in flat
        assert "skip it with the reason" not in flat


@pytest.mark.contract("CAP-DLV-proposal-planning#moonshot-brief", "CAP-DLV-proposal-planning#moonshot-on-request")
def test_planning_and_explicit_requests_share_one_design_call() -> None:
    planning, delegate = raw(PLANNING), raw(DELEGATE)
    for caller in (planning, delegate):
        assert_rule(caller, "`.devkit/managed/essential/moonshot.md`", "one design call", "hard invariants")
        assert "`/kit-moonshot`" not in caller
    assert_rule(
        planning, "settled decisions and sizing", "without rationale", "withhold", "architecture", "source code"
    )
    assert_rule(delegate, "elsewhere", "only when the user asks", "no role file", "never substitute", "as a message")


# SPEC-lighter-spec-pipeline AC-06
@pytest.mark.contract("CAP-DLV-proposal-planning#moonshot-material", "CAP-DLV-proposal-planning#divergence-routing")
def test_the_moonshot_material_keeps_the_classification_and_no_counter_line() -> None:
    planning = raw(PLANNING)
    assert_rule(planning, "return and the classification as one material", "`isolation: brief only`", "`native`")
    assert "materials/<YYYYMMDD>-<proposal-slug>-moonshot.md" in planning
    assert_rule(planning, "lacked context, or no better", "the moonshot material only")
    for text in (planning, raw(WORKER), raw(DELEGATE)):
        flat = " ".join(text.split()).lower()
        assert "divergences <n>, raised <m>, adopted <k>" not in flat
        assert "<direct>+pending" not in flat
        assert "adopted <k>" not in flat
        assert "counted only" not in flat


# SPEC-lighter-spec-pipeline AC-02
def test_a_later_planning_run_with_no_observation_records_its_sweep_on_the_worker_envelope() -> None:
    planning = raw(PLANNING)
    assert_rule(
        planning,
        "write a `feedback` envelope",
        "first return",
        "records an observation or incomplete coverage",
        "latest `feedback` envelope is not pass",
    )
    assert_rule(
        planning,
        "later enabled sweep with no observation writes none",
        "swept=pass recorded=0",
        "`worker` envelope",
    )
