---
id: PROP-challenger-and-planning-direction-balance
title: Overhaul Challenger and Balance Planning Direction Criteria
summary: "Overhauls the Challenger role from a minimal-diff brake into a bidirectional architectural critic and adds explicit trajectory, reversibility and supersession criteria across proposal Planning, ADR writing and pre-proposal discovery."
status: reviewing                     # draft | reviewing | accepted
created_at: 2026-12-09
target_area: capabilities/delivery/
priority: high                        # critical | high | medium | low
size: M                               # advisory estimate, gates nothing: S | M | L | XL (dependent waves)
planning_effort: high                 # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
boundaries:
  owns:
    - capabilities/delivery/
    - capabilities/harness/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/
    - packages/devkit-spec/tests/integration/bundles/spec/
    - packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/
    - packages/devkit-docs/tests/integration/bundles/docs/
    - packages/devkit-catalog/src/devkit_catalog/deep_research/bundle/
    - packages/devkit-catalog/tests/integration/bundles/
    - docs/decisions/2026-12/20261207-brief-only-moonshot-subagent.md
  excludes:
    - packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/subagents/moonshot.md
    - packages/devkit-spec/src/devkit_spec/features/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
workflow: sdd-proposal
---


# [PROP-challenger-and-planning-direction-balance] Overhaul Challenger and Balance Planning Direction Criteria

This proposal rebalances directional judgment across Planning criticism, divergence routing, ADR authoring and
pre-proposal discovery. Planning's first turn rechecked every head-pinned fact at HEAD `3eaed925b` (`scout-01`,
`scout-02`), compared four options (section 3), ran `moonshot`, recorded `PADR-bidirectional-planning-criticism` and
folded `challenger-01`; the rule drafts are in `target-docs.md`. The advisory estimate stays `size: M` (one wave): the source edits across the
`spec`, `docs` and `deep-research` bundles and their tests are path-disjoint and run as parallel leaves, followed by
`uv run devkit sync` and the Living Spec reconciliation of four `capabilities/delivery/` documents.

## 1. Background & Hypothesis

### 1.1 Status-quo and minimal-diff bias in current guidance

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

### 1.2 Why a blanket fix backfires

- **Over-engineering small proposals**: `classification.md:10` routes small work with an open direction to
  `proposal` depth; a blanket preference for long-term rewrites would inflate it.
- **Collision with unchanged criticism**: `planning.md` alone cannot outweigh `challenger.md:14,15,23` and the
  `review-loop.md:64` `P1`.
- **Missed upstream framing**: directions are narrowed in discovery and ADR option framing, outside `planning.md`.

### 1.3 Hypothesis

Making the challenger bidirectional (against unbacked complexity and against under-scoped patches, both judged by
evidence observable now), grading a declared supersession on its transition, defining "better" by named direction
axes and making a cost-now versus cost-later fork a user question keeps small proposals lean, stops automatic `P1`s on
deliberate revisions and surfaces direction tradeoffs instead of settling them silently toward the status quo.

## 2. Spike Questions and Planning Answers

- **Q1 (Challenger structure)**: Keep six items in their order so `lens-fan-out.md:12` and
  `test_review_fanout_guidance.py:41-42` (`items 3-5`, `items 1, 2 and 6`) hold. Item 1 becomes two-sided
  proportionality (unbacked complexity and under-scoped change, both by the evidence rule PD-3); item 2 adds
  reversibility and retired complexity; item 4 separates undeclared conflicts from declared supersessions; item 6 names
  a silent cost-now versus cost-later choice as a hidden decision. Only the `necessity` lens description changes.
- **Q2 (Declared supersession)**: Settled by PD-4. Byte budgets do not constrain it: `review-loop.md` is 7,786 bytes
  (4,502 headroom to the 12,288-byte `test_bundle_budgets.py:17,39-41` limit), not 11,998 as the draft assumed.
- **Q3 (Rubric and escalation)**: Settled by PD-2, PD-3 and PD-5. `planning.md` is 11,075 bytes (1,213 headroom),
  too little for the axes and the evidence rule (`challenger-01`), so a new reference owns them and `planning.md`
  keeps only the routing, question and option sentences.
- **Q4 (Small versus strategic)**: Settled by PD-8: no `effort.md.jinja` edit. `low` Planning already runs no
  `challenger`; `medium` gets the bidirectional challenger; the evidence rule keeps small proposals lean at every effort.
- **Q5 (Decision writing and discovery)**: Settled by PD-9. The one-owner writing rule is
  `CAP-DOCS-docs-bundle` §3 (`CAP-DOCS-docs-bundle.md:104-106`), not `CAP-HARN-agent-guidance`; decision-writing stays
  the sole owner. Deep-research wording cites no document ID (`test_deep_research.py:114-121`).
- **Q6 (`moonshot` unsupported)**: Settled by PD-6: the runner's own minimal and target options, never `moonshot`
  designs, plus the bidirectional challenger.

## 3. Options Compared

| Option | Covers | Cost | Risk | Verdict |
| --- | --- | --- | --- | --- |
| O0 Keep current guidance | nothing | none | bias and automatic `P1` stay | rejected: fails every driver |
| O1 Minimal wording fix (lock-in question, softer `P1`, defined "better") | outcomes 1, 2 | four sentences | no rule escalates the tradeoff; `moonshot`-less hosts unchanged | rejected: misses the escalation outcome |
| O2 Bidirectional challenger, evidence rule and axes in one spec reference, declared-supersession severity, tradeoff question, plain-word docs and discovery wording | all four outcomes | four edited spec-bundle files, one new reference and its skill link, three docs/catalog files, tests | more user questions; evidence judgment stays review-only | **selected** |
| O3 One shared rubric document cited by every bundle, with reversibility tiers (`moonshot` Design A) | all outcomes, strongest consistency | new shared document, tier procedure | deep-research self-containment and decision-writing ownership forbid cross-bundle citation; tiers duplicate effort selection | rejected for the cross-bundle part (the user kept the rule, `answer-01` q1); its in-bundle sharing is adopted in PD-2 |

`moonshot` returned four designs and seven ideas; the classification is in
`materials/20261209-challenger-and-planning-direction-balance-moonshot.md`.

## 4. Proposed Design & Impact

### 4.1 Planning decisions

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

### 4.2 Source edit set (one wave, path-disjoint leaves)

| Leaf | Files | Tests |
| --- | --- | --- |
| spec role and severity | `roles/challenger.md`, `skills/spec/references/review-loop.md`, `skills/spec/references/lens-fan-out.md` | `test_role_contracts.py`, `test_effort_procedure.py`, `test_review_fanout_guidance.py` |
| spec planning | `skills/spec/references/planning.md`, new `skills/spec/references/direction-axes.md`, its link in `skills/spec/SKILL.md.jinja`, `skills/spec/references/worker-records.md` (section 2 `by` sentence) | `test_planning_citation_guidance.py`, `test_answer_decider_guidance.py` and `test_bundle_budgets.py` (unchanged, must pass) |
| docs | `instructions/decision-writing.md` | `test_writing_guidance.py`, `test_decision_template.py` |
| deep-research | `skills/discovery/SKILL.md`, `skills/discovery/roles/idea-challenger.md` | `test_deep_research.py` |

Spec paths are under `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/`, docs under
`packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/`, deep-research under
`packages/devkit-catalog/src/devkit_catalog/deep_research/bundle/`. No Python under
`packages/devkit-spec/src/devkit_spec/features/` parses challenger items, lens names or severity text (`scout-01`).
The handoff writes the "Superseded in part by" line into `ADR-brief-only-moonshot-subagent` from the PADR's
partial-supersession statement (`CAP-DLV-proposal-handoff#padr-promotion`); Development only confirms the line and
changes nothing else in that ADR.

### 4.3 Non-Goals

- **No relaxation of implementation scope discipline**: Development still implements no Non-Goal and no unrequested
  or speculative scope (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/AGENTS.md.jinja:39-40`) and adds no
  unused placeholder command (`CAP-HARN-command-design`). Direction debates belong in discovery and Planning.
- **No inflation of small proposals**: no multi-option matrix, rewrite or tradeoff question where no axis is at stake
  with evidence.
- **No change to `moonshot`**: `moonshot.md`, its brief-only isolation, host matrix and the ban on impersonation
  (`ADR-brief-only-moonshot-subagent`, `ADR-moonshot-design-plus-ideas`) stay.
- **No runtime change**: no CLI flag, envelope field, severity parsing or mechanical rule.
- **No rewrite of accepted ADRs**: `ADR-brief-only-moonshot-subagent` gains only its "Superseded in part by" line.

### 4.4 Other review roles examined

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

### 4.5 Authoring, projection and verification

- Development runs `uv run devkit get-context authoring` and applies `agent-asset-writing` before editing bundle
  assets, and keeps `planning.md` under the 12,288-byte limit.
- After the edits, `uv run devkit sync` updates `.devkit/managed/` and the projected agent files; `uv run devkit sync
  --check` exits `0`.
- Living Spec: write the seven rule drafts (one replacement, six additions) of `target-docs.md` into `CAP-DLV-proposal-planning`,
  `CAP-DLV-delivery-workflows`, `CAP-DLV-delivery-roles` and `CAP-DLV-idea-discovery`.
- Verification: lint, type checks, `just test-affected`, `uv run devkit sync --check` and `uv run devkit rules check`.

## 5. Lifecycle & Retirement Criteria

- **Preliminary decisions**: `decisions/PADR-bidirectional-planning-criticism.md`.
- **Research & evidence**: `materials/` holds the `moonshot` return and classification; `envelopes/` holds the
  `scout` and `challenger` records.
- **On acceptance (`plan-accept`)**: `uv run devkit spec proposal accept challenger-and-planning-direction-balance
  --by user` records `status: accepted` and `gate:plan-accept`; merge `plan-challenger-and-planning-direction-balance`
  and hand off to `dev-challenger-and-planning-direction-balance` with
  `uv run devkit spec proposal handoff challenger-and-planning-direction-balance`; the proposal directory is deleted
  there and its PADR is promoted to an ADR.
- **On rejection**: run no worker and never write `status: rejected` on the base; one base commit deletes this
  proposal and preserves any lasting rejection ADR, useful research, open feedback and prerequisite dispositions with
  the user's decision and reason as one decision sentence in the commit message, then
  `uv run devkit worktree finish plan-challenger-and-planning-direction-balance --discard` discards the Planning
  branch unmerged.
