---
id: ADR-bidirectional-planning-criticism
title: Weigh direction both ways in Planning criticism
summary: For Planning criticism and option routing, we judge smaller and larger changes on the same evidence-backed direction axes, grade declared supersessions on their transition and escalate cost-now versus cost-later forks, to stop silent status-quo bias, accepting more user questions.
proposal: SPEC-challenger-and-planning-direction-balance
supersedes: [ADR-brief-only-moonshot-subagent]
status: accepted
created_at: 2026-12-09
---

# [ADR-bidirectional-planning-criticism] Weigh direction both ways in Planning criticism

## 1. Context & Problem Statement

Every Planning evaluation prompt leans toward the smallest immediate change. The `challenger` role asks what breaks
today without a change and recommends the smallest change that meets the acceptance criteria; the Planning severity
makes any conflict with an accepted ADR or capability a `P1`, including a supersession the proposal declares on
purpose; and `CAP-DLV-proposal-planning#divergence-routing` routes a `moonshot` divergence on an undefined "genuinely
better". A cheaper change that locks in a boundary, keeps duplicated truth or shifts recurring cost onto later work
draws no finding, and the cost-now versus cost-later choice is settled by the agent without the user seeing it.

## 2. Decision Drivers

- Small, local proposals stay lean: no speculative layer or placeholder gains support from the change.
- A deliberate revision of an accepted rule is judged on its transition, not blocked because the old rule exists.
- A tradeoff between immediate cost and long-term structure reaches the user, who decides it.
- The balance holds on hosts where `moonshot` is unsupported, without the Planning runner writing its designs.
- Effort stays proportionate: no new stage, gate, envelope field or mechanical check.

## 3. Considered Options

- **Keep the current guidance**: no edit; the one-way bias and the automatic `P1` on declared supersessions remain.
- **Minimal wording fix**: add a lock-in question to the challenger, soften the `P1` row and define "better"; cheap,
  but no rule makes a cost-now versus cost-later fork reach the user.
- **Bidirectional criticism with evidence-backed axes and escalation** (selected): one set of direction axes and an
  evidence rule owned in a spec-skill reference that the Planning reference and the challenger role cite, a
  declared-supersession severity and a tradeoff question; edits `roles/challenger.md`, `references/review-loop.md`,
  `references/lens-fan-out.md`, `references/planning.md`, the spec skill's reference link and the new reference,
  plus the decision-writing and discovery guidance in plain words.
- **One shared rubric document cited by every bundle, with reversibility tiers**: strongest consistency, but the
  deep-research bundle must stay self-contained and decision-writing owns ADR wording alone, and tiers duplicate the
  effort selection that already scales Planning by reversibility.

## 4. Decision Outcome

Chosen option: **Bidirectional criticism with evidence-backed axes and escalation**, because it meets every driver
without a new stage or check, while the minimal fix leaves the tradeoff unescalated and the shared rubric collides
with bundle self-containment.

- The direction axes are structural coherence and retired complexity, reversibility and lock-in cost, and recurring
  cost against immediate cost; one spec-skill reference owns them and the evidence rule, and the Planning reference
  and the challenger role cite it.
- A structural or long-horizon argument counts only with evidence observable now that the cheaper option itself
  creates or keeps the later cost: a repeated patch, a recorded pending requirement or planned rule, a documented
  recurring cost, a second statement of one fact or rule that the cheaper option itself creates, or a surface whose later change cannot be undone locally (a release, a persisted-data migration,
  deletion of user data, a contract with external consumers). It applies to arguments for more scope and against a
  minimal change alike.
- The challenger tests both unbacked complexity and an under-scoped change, and recommends the simplest change that
  meets the agreed acceptance criteria and the proposal's stated drivers; neither the smaller nor the larger change
  is the default. → the **Bidirectional challenger** draft for `CAP-DLV-delivery-roles` (MUST)
- A Planning conflict with an accepted ADR or capability stays `P1` unless a PADR `supersedes` or a `Replaces` rule
  draft declares it; a declared supersession stays `P1` where its planned transition leaves a changed clause,
  citation or consumer contradicting or undeclared, is `P2` where it leaves the superseded decision's recorded
  drivers unanswered, and is graded against the planned transition, not the files Development has yet to write. →
  the **Declared supersession severity** draft for `CAP-DLV-delivery-workflows` (MUST)
- A divergence is better when, with evidence, it meets the goal, a success outcome or a settled decision better or
  wins on a direction axis, and fails no agreed acceptance criterion. → the **Direction-weighed divergence routing**
  draft for `CAP-DLV-proposal-planning` (MUST)
- When two viable options, neither of which a rule forces or blocks, diverge so that the cheaper one now is worse on a direction axis with evidence, and the
  proposal's stated drivers and the user's settled decisions do not rank them, the Planning runner asks the user a
  question titled `Direction tradeoff: ...`, which only the user answers, also under `plan-accept = "auto"`. → the **Direction tradeoff question** draft for
  `CAP-DLV-proposal-planning` (MUST)
- When the stated drivers or settled decisions rank such options (neither forced or blocked by a rule), the runner records a Planning decision naming the
  deciding driver or decision. → the **Ranked tradeoff decision** draft for `CAP-DLV-proposal-planning` (MUST)
- When Planning compares options at `high`, or skips `moonshot` at `medium` or `high`, and a direction axis is at
  stake with evidence, the minimal change and the target-structure option are among the runner's own compared
  options, never presented as `moonshot` designs. → the **Minimal and target options** draft for
  `CAP-DLV-proposal-planning` (MUST)

Supersedes in part `ADR-brief-only-moonshot-subagent`: the statements that only rule-forced and rule-blocked better divergences reach the user and that an unblocked better idea becomes a Planning decision.

The replacement keeps that ADR's drivers: the tradeoff question is one more question of the existing round, with no
gate, dial or ledger (under `plan-accept = "auto"` an open one stops for the user through the existing question
hold), and its options are the two compared options rather than the keep-the-rule, exception or ADR
revision choices that its option D5 found empty for an unblocked idea. An unblocked better divergence the tradeoff
question does not catch still becomes a Planning decision.
`ADR-moonshot-design-plus-ideas` keeps its decisions: the divergence classes stay.

## 5. Consequences

- Positive: a declared revision no longer meets an automatic `P1`; the user sees cost-now versus cost-later forks.
- Negative: Planning may ask more questions, and under `plan-accept = "auto"` an open `Direction tradeoff:` question
  stops for the user; a challenger judges evidence quality, which stays review-only.
- Risk: an agent may stretch "evidence observable now" to justify scope; the evidence list is closed and the
  challenger attacks unbacked complexity in the same item.
- Follow-up: if most Planning question rounds carry a question titled `Direction tradeoff:`, narrow the trigger.

## 6. Confirmation

Review only for the judgments. Guidance tests pin the wording:
`packages/devkit-spec/tests/integration/bundles/spec/test_role_contracts.py` (both sides of the challenger checklist
and its citation of the axes reference), `packages/devkit-spec/tests/integration/bundles/spec/test_effort_procedure.py`
(declared-supersession severity), `packages/devkit-spec/tests/integration/bundles/spec/test_planning_citation_guidance.py`
(axes, evidence rule, routing, tradeoff question and options),
`packages/devkit-spec/tests/integration/bundles/spec/test_review_fanout_guidance.py` (lens sets),
`packages/devkit-docs/tests/integration/bundles/docs/test_writing_guidance.py` and
`packages/devkit-catalog/tests/integration/bundles/test_deep_research.py`.
