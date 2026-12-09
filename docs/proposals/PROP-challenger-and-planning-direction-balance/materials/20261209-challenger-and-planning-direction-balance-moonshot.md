---
id: MAT-challenger-and-planning-direction-balance-moonshot
created_at: 2026-12-09
---

# [MAT-challenger-and-planning-direction-balance-moonshot] Moonshot pass for the direction-balance proposal

The first Planning turn spawned the native `moonshot` subagent (claude-code status `native`). Its brief held only the
goal (rebalance the critic, the alternative comparison, decision-record guidance and premise brainstorming toward
reversibility and recurring cost), the four success outcomes (small plans stay lean; a declared revision is judged on
merit; a cheap-now versus better-later divergence reaches the human; the balance holds where the alternative designer
is unavailable), the hard invariants (designer isolation, implementation-stage discipline, no secrets or destructive
operations, published compatibility contracts) and the settled constraints (guidance text, docs and tests only; one
batch of parallel edits; carried end to end). It received no repository paths, capabilities or conventions and made
no tool calls.

## 1. Return (condensed; wording kept where it carries the idea)

### Design A (primary): Horizon Ledger plus Fork escalation

- One canonical rubric, the Horizon Ledger, that every evaluation prompt references instead of carrying its own
  criteria. Six axes: cost now, carrying cost, reversibility (two-way or one-way door), lock-in, completeness against
  the stated goal, decision consistency (consistent, declared revision, undeclared conflict).
- **Evidence rule**: a structural or long-horizon argument counts only when it cites something observable now: the
  same patch made more than once, a recorded pending requirement, a documented recurring cost, or a one-way-door
  surface the change touches. Hypothetical future features score zero.
- **Reversibility tiers**: Tier 0 (local, two-way, no recorded decision touched) keeps today's lean critic questions;
  Tier 1 adds "what recurring cost does this keep paying and what does it lock in"; Tier 2 (one-way door) runs the full
  ledger and a two-horizon pre-mortem (too big, too small). The planner proposes the tier; an upward challenge wins.
- **Declared revision protocol**: a plan overriding an earlier decision states a revision block (what it supersedes,
  why, what migrates, what goes stale). An undeclared conflict stays blocking; a declared revision blocks only when a
  merit check fails: migration cost stated, every dependent surface listed, and a reason stronger than the reason
  originally recorded (Chesterton's fence).
- **Fork escalation**: when the cheapest option and the best option on carrying cost, reversibility and lock-in
  differ with evidence, the planner presents a Fork block (cost now, carrying cost, reversibility, lock-in,
  recommendation) and may not pick silently. The critic gets a blocking "unsurfaced fork" check.
- **Alternative comparison**: "better" becomes an axis-by-axis comparison; adopting needs named winning axes; split
  wins are a Fork.
- **Designer unavailable**: record "independent alternatives: unavailable", apply the ledger to the plan and its own
  considered options including the current state, add a critic question on one-way doors; a Tier 2 plan then always
  produces a Fork or confirmation note for the human.
- **Decision records**: "keep the current state" stays required and gets the same ledger row (its carrying cost).
- **Premise brainstorm**: "which premise, if wrong, is a one-way door?" and "what would we regret not deciding now,
  with evidence?".
- **Tests**: a reference test that every prompt cites the ledger; text fixtures for the tier, revision, fork and
  unavailable paths; contract snapshots for published formats.
- Assumptions: prompts can share one document (A1); verdict classes can map onto existing severities (A2); a
  human-escalation point exists (A3); decisions are addressable (A4); hosts can detect the missing designer (A5);
  tier self-classification is behavioral and unverified (A6); prompt wording is not a published contract (A7).

### Design B: adversarial critic pair

A minimalist critic (today's questions) and a structuralist critic (recurring cost, lock-in, symptom patch, bound by
the evidence rule); disagreements become Forks; Tier 0 runs only the minimalist. Costs two critic runs.

### Design C: every plan opens with a decision table

Options (current state and cheapest patch included) with ledger columns; the critic attacks the table. Tier 0 may
state "single obvious option, two-way door" in one line.

### Design D: minimal variant

Edit only four sentences (critic lock-in question; undeclared conflict blocks, declared revision judged on merit;
define "better"; add reversibility and recurring cost to decision options). No tiers, no Fork; outcome 3 only
partly met.

### Loose ideas

Recurrence counter from history; Fork answer recorded as a decision; expiry trigger on a cheap choice; one-sentence
symmetric burden of proof ("neither the smaller nor the larger change is the default"); two-horizon pre-mortem alone
for Tier 2; at most one Fork per plan; a negative fixture where a Tier 0 placeholder must still draw the speculation
finding.

## 2. Classification against the Planning design

| # | Divergence | Class | Route |
| --- | --- | --- | --- |
| 1 | One shared rubric that the spec-bundle prompts (challenger, divergence routing, option comparison) reference | genuinely better, no rule blocks | Planning decision PD-2: one spec reference (`direction-axes.md`) owns the three direction axes; `planning.md` and `challenger.md` cite it |
| 2 | The same single rubric shared across the docs and deep-research bundles | rule-forced: the deep-research bundle must be self-contained and cite no document ID (`test_deep_research.py:114-121`), and decision-writing is the sole owner of ADR writing wording (`CAP-DOCS-docs-bundle` §3) | Question q1 (keep the rule / one-off exception / ADR revision candidate); the user kept the rule (`answer-01` q1), not adopted |
| 3 | Evidence rule: a structural argument counts only with something observable now | genuinely better, no rule blocks | Planning decision PD-3 (replaces the vaguer "grounded driver") |
| 4 | Reversibility tiers 0/1/2 with planner-proposed tier and critic override | lacked context: `activity-effort` already scales Planning by reversibility (`effort.md.jinja:11-13`) and the evidence rule keeps Tier 0 lean | count only |
| 5 | Chesterton's fence merit check on a declared revision | genuinely better, no rule blocks | Planning decision PD-4 (supersession must answer the superseded decision's recorded drivers) |
| 6 | Blocking "unsurfaced fork" critic check | lacked context: a `Decision needed:` finding already holds `plan-accept` until the user settles it | count only |
| 7 | Fork block format (cost now, carrying cost, reversibility, lock-in, recommendation) | no better: the Step 4 question format already carries options, context and one recommendation; PD-5 names the tradeoff fields | count only |
| 8 | Designer unavailable: Tier 2 always yields a Fork or confirmation note | no better: PD-6's explicit minimal-change versus target-architecture comparison feeds the same escalation trigger | count only |
| 9 | Design B, two critics with opposite mandates | lacked context: lens fan-out already lets one `challenger` pass run concurrent lenses at the orchestrator's judgment | count only |
| 10 | Design C, decision table opening every plan | no better: inflates small proposals, against outcome 1 | count only |
| 11 | Design D, minimal four-sentence edit | no better: misses outcome 3; kept as option O1 in the comparison | count only |
| 12 | Recurrence counter from history | lacked context: subsumed by the evidence rule (PD-3) | count only |
| 13 | Fork answer recorded as a decision | lacked context: `answer` envelopes and PADRs already record it | count only |
| 14 | Expiry trigger on a cheap choice | lacked context: ADR Consequences already require a follow-up to name its trigger | count only |
| 15 | Symmetric burden of proof sentence | genuinely better, no rule blocks | Planning decision PD-1 (challenger framing) |
| 16 | Two-horizon pre-mortem | no better: adds a procedure step where the bidirectional checklist covers both failure directions | count only |
| 17 | At most one Fork per plan | lacked context: Planning already asks every question in one round | count only |
| 18 | Negative fixture: an unbacked placeholder must still draw the speculation finding | genuinely better, no rule blocks | Planning decision PD-7 (guidance test keeps both sides of item 1) |

divergences 18, raised 1, adopted 0
