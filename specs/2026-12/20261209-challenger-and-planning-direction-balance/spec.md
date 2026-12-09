---
id: SPEC-challenger-and-planning-direction-balance
title: Overhaul Challenger and Balance Planning Direction Criteria
summary: Overhauls the Challenger role from a minimal-diff brake into a bidirectional architectural critic and adds explicit trajectory, reversibility and supersession criteria across proposal Planning, ADR writing and pre-proposal discovery.
status: in-progress
created: 2026-12-09
related_capabilities:
  - CAP-DLV-proposal-planning
  - CAP-DLV-delivery-workflows
  - CAP-DLV-delivery-roles
  - CAP-DLV-idea-discovery
related_usecases: []
workflow: sdd-spec-feature
---
# [SPEC-challenger-and-planning-direction-balance] Overhaul Challenger and Balance Planning Direction Criteria

## 1. Problem Statement & Motivation

Handed off on 2026-12-09 with the accepted Planning direction `ADR-bidirectional-planning-criticism`.
- **Preserved Materials**: `docs/materials/2026-12/20261209-challenger-and-planning-direction-balance`
- Target Docs Blueprint: `PROP-challenger-and-planning-direction-balance-target` (Living Spec targets for this plan and reconcile.md)

This spec rebalances directional judgment across Planning criticism, divergence routing, ADR authoring and
pre-proposal discovery. Planning rechecked every head-pinned fact at HEAD `3eaed925b`, compared four options, ran
`moonshot`, recorded `ADR-bidirectional-planning-criticism` and wrote the rule drafts in `target-docs.md`. The source
edits across the `spec`, `docs` and `deep-research` bundles and their tests are path-disjoint, followed by
`uv run devkit sync` and the Living Spec reconciliation of four `capabilities/delivery/` documents.

### 1.0 Background & Hypothesis

#### 1.1 Status-quo and minimal-diff bias in current guidance

Proposal Planning settles direction before implementation (`CAP-DLV-proposal-planning`). Every evaluation prompt in
Planning and decision authoring protects the status quo and the smallest immediate diff, while long-term structure,
reversibility and recurring cost stay unstated:

1. **`challenger.md` is a one-way minimal-diff brake**
   (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/roles/challenger.md`):
   - The purpose line (`:8`) frames the role around finding what would make a proposal "fail or unnecessary".
   - Item 1 (`:14`) tests "what breaks today without it": a structural investment preventing recurring drift fails it
     by construction.
   - Item 2 (`:15`), the recommendation rule (`:23`, "Recommend the smallest change that meets the agreed acceptance
     criteria") and the Return line (`:29`, "the simpler alternative ... in `suggested_action`") push toward the
     smallest patch; nothing flags a patch that locks in a boundary, duplicates truth or adds recurring cost.
2. **The Planning `P1` treats every ADR or capability conflict as a defect**:
   - `skills/spec/references/review-loop.md:64` defines Planning `P1` as "The design fails, or conflicts with an
     accepted ADR or capability"; it does not separate an undeclared contradiction from a supersession the proposal
     declares with a PADR `supersedes` or a `Replaces` rule draft. The implementer never relabels severity (`:68`).
   - `skills/spec/references/lens-fan-out.md:12` groups challenger items 1, 2 and 6 under the `necessity` lens
     ("necessity against the project's guardrails, simpler alternatives, ..."), with no structural-health check.
   - `CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor` restates one `P1` per review kind
     ("a failing or conflicting design", `CAP-DLV-delivery-workflows.md:210-213`).
3. **`planning.md` routes `moonshot` divergences on an undefined predicate and has no tradeoff escalation**:
   - `skills/spec/references/planning.md:31-34` and `CAP-DLV-proposal-planning#divergence-routing` route on
     "genuinely better" with no criteria.
   - No rule makes a cost-now versus cost-later choice reach the user in the step 4 question round (`planning.md:41`).
   - Where `moonshot` is `unsupported` (Antigravity,
     `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/subagents/moonshot.md:17`), `planning.md:29` skips it
     with a reason and forbids writing its designs, leaving no counterweight to the challenger's pressure.
4. **`decision-writing.md` requires the status-quo option without symmetric drivers**
   (`packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/decision-writing.md`): Context asks for
   "the current failure or cost" (`:32`), Decision Drivers says only "one line per criterion" (`:34`), and Considered
   Options requires keeping the current state when viable (`:35-36`), with no prompt for reversibility or recurring
   cost.
5. **Pre-proposal discovery lacks a minimal-change versus target-structure contrast**:
   `packages/devkit-catalog/src/devkit_catalog/deep_research/bundle/skills/discovery/SKILL.md:30,34` asks for
   "materially different plausible premises" and adoption/operating cost, and `discovery/roles/idea-challenger.md:14-15`
   preserves unconventional premises, but neither contrasts the two premises or treats existing decisions as revision
   cost rather than grounds to discard.

#### 1.2 Why a blanket fix backfires

- **Over-engineering small proposals**: `classification.md:10` routes small work with an open direction to
  `proposal` depth; a blanket preference for long-term rewrites would inflate it.
- **Collision with unchanged criticism**: `planning.md` alone cannot outweigh `challenger.md:14,15,23` and the
  `review-loop.md:64` `P1`.
- **Missed upstream framing**: directions are narrowed in discovery and ADR option framing, outside `planning.md`.

#### 1.3 Hypothesis

Making the challenger bidirectional (against unbacked complexity and against under-scoped patches, both judged by
evidence observable now), grading a declared supersession on its transition, defining "better" by named direction
axes and making a cost-now versus cost-later fork a user question keeps small proposals lean, stops automatic `P1`s on
deliberate revisions and surfaces direction tradeoffs instead of settling them silently toward the status quo.

## 2. User Stories

- **US-1**: As a Planning runner, I want the `challenger` to attack both unbacked complexity and under-scoped patches
  on the same evidence rule, so that a structural investment is not refused by construction and a speculative layer
  still is.
- **US-2**: As a proposal author revising an accepted decision on purpose, I want a declared supersession graded on its
  planned transition, so that the old rule's existence alone is not an automatic `P1`.
- **US-3**: As the user, I want a cost-now versus cost-later fork the stated drivers do not rank put to me as a
  `Direction tradeoff:` question that only I answer, so that the agent never settles it silently toward the status quo.
- **US-4**: As an ADR author or discovery coordinator, I want plain-word prompts for recurring cost, reversibility
  and a minimal versus target-structure contrast, so that direction is not narrowed before Planning.

## 3. Non-Goals

1. **Scope Excluded**: no relaxation of Development scope discipline; Development still implements no Non-Goal and
   no unrequested or speculative scope, and direction debates stay in discovery and Planning.
2. **Scope Excluded**: no inflation of small proposals: no multi-option matrix, rewrite or tradeoff question where no
   direction axis is at stake with evidence observable now; `effort.md.jinja` stays unchanged.
3. **Scope Excluded**: no change to `moonshot`: `moonshot.md`, its brief-only isolation, host matrix and the ban on the
   runner writing its designs stay.
4. **Scope Excluded**: no runtime change: no CLI flag, envelope field, severity parsing or mechanical rule; nothing
   under `packages/devkit-spec/src/devkit_spec/features/` changes.
5. **Scope Excluded**: no rewrite of accepted ADRs: `ADR-brief-only-moonshot-subagent` keeps only its existing
   "Superseded in part by" line from the handoff; `code-reviewer`, `reconcile-reviewer` and `ux-reviewer` stay
   unchanged (section 6.2).

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] The challenger role is bidirectional
- **Given** `roles/challenger.md` of the `spec` bundle
- **When** `uv run pytest packages/devkit-spec/tests/integration/bundles/spec/test_role_contracts.py` runs
- **Then** it exits `0`, and the role file keeps six numbered items whose item 1 tests both unbacked complexity and an
  under-scoped change, cites `.devkit/managed/spec/skills/spec/references/direction-axes.md` as read at every effort,
  recommends the simplest change that meets the agreed acceptance criteria and the proposal's stated drivers with
  neither the smaller nor the larger change as default, and asks for the simpler or the more durable alternative in
  `suggested_action`; the phrase "Recommend the smallest change" no longer occurs.

### [AC-02] One reference owns the direction axes, the evidence rule and "better"
- **Given** the new `skills/spec/references/direction-axes.md`
- **When** `test_planning_citation_guidance.py` and `test_bundle_budgets.py` run
- **Then** both exit `0`: the reference names the three axes, the closed evidence list (repeated patch, recorded
  pending requirement or `[planned]` rule, documented recurring cost, a second statement the cheaper option creates,
  a surface whose later change cannot be undone locally), states that touching a document contract or an accepted
  decision alone is no evidence, applies the rule to both directions, defines "better", and is linked from the `spec`
  skill.

### [AC-03] A declared supersession is graded on its planned transition
- **Given** `skills/spec/references/review-loop.md` section 3
- **When** `test_effort_procedure.py` runs
- **Then** it exits `0`: the Planning `P1` cell keeps an undeclared conflict as `P1`, and one sentence below the table
  grades a declared supersession (PADR `supersedes` or a `Replaces` draft) against the planned transition: `P1` for a
  changed clause, citation or consumer left contradicting or undeclared, `P2` for the superseded decision's drivers left
  unanswered, `P3` with `Decision needed:` where only the user's tradeoff choice remains.

### [AC-04] Lens sets keep their item ownership
- **Given** `skills/spec/references/lens-fan-out.md`
- **When** `test_review_fanout_guidance.py` runs
- **Then** it exits `0`: the `challenger` row keeps `items 3-5` and `items 1, 2 and 6`, and the `necessity` lens names
  two-sided proportionality and reversibility instead of only simpler alternatives.

### [AC-05] Planning routes divergences by the axes, asks tradeoff questions and compares minimal and target options
- **Given** `skills/spec/references/planning.md`
- **When** `test_planning_citation_guidance.py` runs
- **Then** it exits `0`: divergence routing cites the direction reference for "better" and no longer says "genuinely
  better"; a fork no driver or settled decision ranks becomes a question titled `Direction tradeoff: <subject>` with
  immediate cost, later cost, reversibility, affected rules and one recommendation; a ranked fork becomes a Planning
  decision naming the deciding driver; at `high` comparison or a `moonshot` skip at `medium` or `high` with an axis at
  stake, the runner's own options include the minimal change and the target-structure option, labelled as its own;
  `planning.md` stays at or under 12,288 bytes.

### [AC-06] Only the user answers a `Direction tradeoff:` question
- **Given** `skills/spec/references/worker-records.md` section 2
- **When** `test_planning_citation_guidance.py` and `test_answer_decider_guidance.py` run
- **Then** both exit `0`: section 2 states that a `Direction tradeoff:` answer carries `by: user`, except the
  `choice: null` closure of a return to Backlog for decomposition, and that an open one holds `plan-accept` also under
  `plan-accept = "auto"`.

### [AC-07] Decision writing prompts symmetric drivers
- **Given** `instructions/decision-writing.md` of the `docs` bundle
- **When** `test_writing_guidance.py` and `test_decision_template.py` run
- **Then** both exit `0`: Context asks for recurring cost or lock-in beside the current failure or cost; Decision
  Drivers prompts reversibility, structural coherence and recurring cost, only those that bear on the decision;
  Considered Options asks for both a minimal and a structural change when both are viable; the pinned sentences stay;
  the file cites no other bundle.

### [AC-08] Discovery contrasts minimal and target premises, self-contained
- **Given** `skills/discovery/SKILL.md` and `skills/discovery/roles/idea-challenger.md` of `deep-research`
- **When** `uv run pytest packages/devkit-catalog/tests/integration/bundles/test_deep_research.py` runs
- **Then** it exits `0`: step 3 develops a minimal-change premise beside a target-structure premise, treating existing
  decisions as revision or adoption cost; the idea challenger checks premature complexity and short-sighted patching
  alike and still accepts zero findings; no document ID occurs in the bundle.

### [AC-09] Living Spec, projection and rules agree
- **Given** the source edits above
- **When** `uv run devkit sync`, then `uv run devkit sync --check` and `uv run devkit rules check` run
- **Then** each check exits `0`; the seven rules of `target-docs.md` are written into `CAP-DLV-proposal-planning`,
  `CAP-DLV-delivery-workflows`, `CAP-DLV-delivery-roles` and `CAP-DLV-idea-discovery` (the replacement under the name
  **Divergence routing**), and `ADR-bidirectional-planning-criticism` traces each outcome clause to its rule ID.

## 5. Assumptions

- The handoff already wrote the "Superseded in part by `ADR-bidirectional-planning-criticism`" line into
  `ADR-brief-only-moonshot-subagent` (confirmed at line 12); Development changes nothing in that ADR.
- New rules are inserted after the rule `target-docs.md` names and the following rules are renumbered; every citation
  uses rule IDs, so renumbering breaks none.
- The capability rules keep the evidence form of `target-docs.md` (a test path) instead of "Review only".

## 6. Carried Planning Notes

### 6.1 Planning decisions

- **PD-1 Bidirectional challenger**: `challenger.md` tests both unbacked complexity and under-scoped changes and
  recommends "the simplest change that meets the agreed acceptance criteria and the proposal's stated drivers";
  neither the smaller nor the larger change is the default. A smaller patch that trades away reversibility, coherence
  or recurring cost with evidence is named, and an unsettled choice is `Decision needed:`. The Return line asks for
  the simpler or the more durable alternative in `suggested_action`.
- **PD-2 One owner for the axes**: a new reference `skills/spec/references/direction-axes.md`, linked from the spec
  skill, owns the three direction axes (structural coherence and retired complexity; reversibility and lock-in cost;
  recurring cost against immediate cost), the evidence rule and the meaning of "better". `planning.md` cites it;
  `challenger.md` cites it by its managed path and tells the challenger to read it at every effort, as it cites
  `review-loop.md` (`challenger-01` #2, #3). `review-loop.md` owns severity; `lens-fan-out.md` owns the lens sets.
- **PD-3 Evidence rule**: a structural or long-horizon argument counts only with evidence observable now that the
  cheaper option itself creates or keeps the later cost: a repeated patch, a recorded pending requirement or
  `[planned]` rule, a documented recurring cost, a second statement of one fact or rule that the cheaper option itself
  creates (`challenger-02` #2), or a surface whose later change cannot be undone locally, reusing the
  `activity-effort` list (a release, a persisted-data migration, deletion of user data, a contract with external
  consumers). Touching a document contract or an accepted decision alone is no evidence (`challenger-01` #4). It
  applies to arguments for more scope and against a minimal change alike.
- **PD-4 Declared supersession severity**: an undeclared conflict with an accepted ADR or capability stays `P1`. A
  declared one (a PADR `supersedes` or a `Replaces` draft) is judged against the planned transition (edit set, rule
  drafts, PADRs), never the files Development has yet to write: `P1` where a changed clause, citation or consumer is
  left contradicting or undeclared, `P2` where the superseded decision's recorded drivers are left unanswered, `P3`
  with `Decision needed:` where only the user's tradeoff choice remains (`challenger-01` #5, #6, #10).
  `review-loop.md` section 3 holds it in its Planning `P1` cell plus one sentence below the table.
- **PD-5 Tradeoff question**: when two viable options, neither of which a rule forces or blocks, diverge so that the one cheaper now is worse on a direction axis
  with evidence, and the proposal's stated drivers and the user's settled decisions do not rank them, the runner asks
  the user in the step 4 round with a question titled `Direction tradeoff: <subject>` (immediate cost, later cost,
  reversibility, affected rules, one recommendation); when they rank them, it records a Planning decision naming the
  deciding driver (`challenger-01` #8, #11). "Better" in divergence routing means meeting the goal, a success outcome
  or a settled decision better, or winning on an axis, with evidence and no failed acceptance criterion
  (`challenger-01` #7); an unblocked better divergence the tradeoff rule does not catch stays a Planning decision.
  This supersedes in part `ADR-brief-only-moonshot-subagent`: both its statement that only rule-forced and
  rule-blocked better divergences reach the user and its statement that an unblocked better idea becomes a Planning
  decision (`challenger-01` #1, `challenger-02` #1). Only the user answers a `Direction tradeoff:` question
  (`answer-01` q2): its `answer` record carries `by: user`, except the `choice: null` closure that ends Planning on a
  return to Backlog for decomposition (`challenger-04` #1), and an open one holds `plan-accept` even when
  `plan-accept` is `auto`; `worker-records.md` section 2, which owns the `by` values, states
  it.
- **PD-6 Minimal and target options**: when Planning compares options at `high`, or skips `moonshot` at `medium` or
  `high`, and an axis is at stake with evidence, the runner's own compared options include the minimal change and the
  target-structure option, labelled as its own (`challenger-01` #14). `moonshot.md` and its isolation stay untouched.
- **PD-7 Tests pin both directions**: `test_role_contracts.py` pins both sides of challenger item 1 and its citation
  of `direction-axes.md`; `test_effort_procedure.py` the declared-supersession severity;
  `test_planning_citation_guidance.py` the axes, evidence rule, routing, `Direction tradeoff:` question, its user-only
  answer in `worker-records.md` and options;
  `test_review_fanout_guidance.py` keeps the lens sets; `test_writing_guidance.py` and `test_deep_research.py` the
  docs and discovery additions. No new harness (`challenger-01` #12).
- **PD-8 No effort change**: `effort.md.jinja` stays unchanged (Q4).
- **PD-9 Plain-word docs and discovery wording**: `decision-writing.md` adds, beside its pinned sentences
  (`test_decision_template.py:37-40`), recurring cost or lock-in to Context, a reversibility / coherence / recurring
  cost prompt to Decision Drivers ("only those that bear on the decision"), and both options when a minimal and a
  structural change are viable. `discovery/SKILL.md` step 3 and `idea-challenger.md` item 2 add the minimal versus
  target premise contrast and the symmetric check, self-contained, keeping zero findings valid. Neither cites the
  spec bundle's `direction-axes.md` or any other bundle (the user kept the rule, `answer-01` q1).
  `templates/decision.md`, `design-critic.md` and `discovery-critic.md` stay unchanged: the template defers option
  wording to decision-writing (`templates/decision.md:23-24`), and the critics' "smallest" phrases name refinements and
  checks, not design direction.

### 6.2 Other review roles examined

The user asked whether the other review roles carry the same one-directional bias (`scout-03`). Examined:
`roles/code-reviewer.md`, `roles/reconcile-reviewer.md`, `roles/ux-reviewer.md`, the skills they run
(`skills/spec-review/SKILL.md` with `references/scope-extension.md`, `skills/spec-sync/SKILL.md`,
`skills/spec-ux-review/SKILL.md`), the Code review and Reconcile columns of `review-loop.md` section 3 and their
`lens-fan-out.md` rows. None states "smallest", "minimal", "simplest" or "keep existing"; those words occur only in
`challenger.md`. No change is drafted, because these roles verify a direction already accepted at `plan-accept`
rather than choose one:

- **Code review and Reconcile `P1` ("contract")**: in Development a declared supersession is part of the handed-off
  contract. The handoff writes the superseded ADR's "Superseded in part by" line
  (`CAP-DLV-proposal-handoff#padr-promotion`) and `spec-sync` deletes the rule a delivered `Replaces` draft names
  (`skills/spec-sync/SKILL.md:32-38`), so no live text still states the old contract.
- **Unrequested scope** (`spec-review/SKILL.md:27,35`) and **scope-extension admission**
  (`scope-extension.md:9-17`): judged against the accepted spec and its `_Boundary:`; a refactor or section the plan
  names is in scope. This is the Development scope discipline the first non-goal in section 4.3 keeps.
- **Reconcile coverage** (`reconcile-reviewer.md:15-20`): limited to what `diff_scope` adds or changes and pushes
  delivered `[planned]` rules to be unmarked, toward the change rather than the status quo.
- **UX review** (`spec-ux-review/SKILL.md:44,57-58`): R5 checks labels against the use case's terms, which a drafted
  use case carries for a new term; unchanged linked screens keep their rule results; findings carry no severity.
