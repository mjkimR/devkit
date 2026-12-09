---
id: PADR-bidirectional-planning-criticism
title: Weigh direction both ways in Planning criticism
summary: For Planning criticism and option routing, we judge smaller and larger changes on the same evidence-backed direction axes, grade declared supersessions on their transition and escalate cost-now versus cost-later forks, to stop silent status-quo bias, accepting more user questions.
proposal: PROP-challenger-and-planning-direction-balance
status: draft
created_at: 2026-12-09
---

# [PADR-bidirectional-planning-criticism] Weigh direction both ways in Planning criticism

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
- **Bidirectional criticism with evidence-backed axes and escalation** (selected): one set of direction axes owned in
  the Planning reference, an evidence rule applied to both directions, a declared-supersession severity and a
  mandatory tradeoff question; edits five spec-bundle files and the docs and deep-research guidance in plain words.
- **One shared rubric document cited by every bundle, with reversibility tiers**: strongest consistency, but the
  deep-research bundle must stay self-contained and decision-writing owns ADR wording alone, and tiers duplicate the
  effort selection that already scales Planning by reversibility.

## 4. Decision Outcome

Chosen option: **Bidirectional criticism with evidence-backed axes and escalation**, because it meets every driver
without a new stage or check, while the minimal fix leaves the tradeoff unescalated and the shared rubric collides
with bundle self-containment.

- The direction axes are structural coherence and retired complexity, reversibility and lock-in cost, and recurring
  cost against immediate cost; the Planning reference owns them.
- A structural or long-horizon argument counts only with evidence observable now (a repeated patch, a recorded
  pending requirement or planned rule, a documented recurring cost, or a hard-to-reverse surface the change touches),
  whether it argues for more scope or against a minimal change.
- The challenger tests both unbacked complexity and an under-scoped change, and recommends the simplest change that
  meets the agreed acceptance criteria and the proposal's stated drivers; neither the smaller nor the larger change
  is the default. → the **Bidirectional challenger** draft for `CAP-DLV-delivery-roles` (MUST)
- A conflict with an accepted ADR or capability that the proposal does not declare stays a Planning `P1`; a declared
  supersession (a PADR with `supersedes` or a `Replaces` rule draft) is graded on its transition. → the **Declared
  supersession severity** draft for `CAP-DLV-delivery-workflows` (MUST)
- A divergence is better only when it wins on a direction axis with evidence and fails no agreed acceptance
  criterion; one that also costs more now or loses on another axis is a tradeoff. → the **Direction-weighed
  divergence routing** draft for `CAP-DLV-proposal-planning` (MUST)
- When two viable options diverge so that the cheaper one now is worse on a direction axis with evidence, the
  Planning runner puts the choice to the user in the question round. → the **Direction tradeoff question** draft for
  `CAP-DLV-proposal-planning` (MUST)
- When Planning compares options at `high`, or skips `moonshot` at `medium` or `high`, and a direction axis is at
  stake, the minimal change and the target-structure option are among the runner's own compared options, never
  presented as `moonshot` designs. → the **Minimal and target options** draft for `CAP-DLV-proposal-planning` (MUST)

## 5. Consequences

- Positive: a declared revision no longer meets an automatic `P1`; the user sees cost-now versus cost-later forks.
- Negative: Planning may ask more questions; a challenger judges evidence quality, which stays review-only.
- Risk: an agent may stretch "evidence observable now" to justify scope; the evidence list is closed and the
  challenger attacks unbacked complexity in the same item.
- Follow-up: if Planning records show tradeoff questions on most proposals, narrow the trigger; the trigger is the
  share of `worker` question rounds carrying a direction tradeoff question.

## 6. Confirmation

Review only for the judgments; guidance tests pin the wording: the restating rule drafts above and
`packages/devkit-spec/tests/integration/bundles/spec/test_review_fanout_guidance.py`,
`packages/devkit-spec/tests/integration/bundles/spec/test_effort_procedure.py` and
`packages/devkit-spec/tests/integration/bundles/spec/test_role_contracts.py`.
