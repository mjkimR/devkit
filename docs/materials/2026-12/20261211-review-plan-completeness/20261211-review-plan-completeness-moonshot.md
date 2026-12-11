# Moonshot return and divergence classification: PROP-review-plan-completeness

Host status: native (isolated `moonshot` subagent, brief only, no repository or web access).

## Brief given

The brief contained only the goal (the final reviewer catches dropped plan, task and cross-wave commitments, grades omission severity consistently and does not flag in-intent choices) and its success outcomes. It also gave the settled constraints: no per-wave independent review, no denser per-task handoff ledgers, no mandatory lens-split thresholds and a moderate guidance-level budget. The hard invariants were no secrets, no destructive operations and no breaking of published contracts.

## Returned designs (condensed)

- **A: blind obligation reconstruction with consequence-keyed severity.** The reviewer works in this order:
  1. It derives an obligation inventory from the spec, plan and tasks before it reads the handoffs. The inventory focuses on "erasable" classes: cleanup, migration, error branches, verification steps and task deliverables.
  2. It gives each obligation a verdict: delivered, delivered-differently-in-intent, missing or contradicted.
  3. It reads the handoffs last and re-grades each logged deviation independently.

  Severity follows a fixed consequence rubric. Disclosure is recorded as a separate process tag and never lowers severity. A finding at Major or above must name the purpose it breaks (the "purpose test"). The rubric comes with calibration examples.
- **B: omission probes written at plan time.** The verification plan gets a read-only check for each cleanup or migration item, for example "no references to X". The checks run before the final review.
- **C: deferral debt with mandatory closure.** Each deferral cites the plan or task item it defers. Open deferrals are collected across waves and handed to the reviewer as a checklist. An optional final "closure wave" handles them.
- **D: predicted footprint diff.** The predicted touch set is compared with the actual one. Untouched predicted files become leads for omissions.
- **E: two-phase reviewer.** One agent plays an omission hunter and then a defender.
- **F: disclosure-blind grading.** The reviewer grades without seeing the handoffs and attaches the disclosure tag afterwards.
- **Loose ideas:**
  - A severity calibration set.
  - Purpose links in the plan.
  - Writing cleanup items as verifiable end states ("done means removed").
  - A report limited to exceptions.
  - A mechanical digest of open deferrals before the review.
  - Retrospective counts of silent omissions.

## Classification against the Planning design

| Divergence | Class | Route |
| --- | --- | --- |
| A: reviewer derives commitments from `spec.md`/`plan.md`/`tasks.md` first and reads `## Wave handoffs` last | better, blocked by no rule (it protects the `code-reviewer` "unbiased by self-assessment" mandate the proposal itself cites) | Planning decision D3 in `proposal.md` |
| A: "disclosure never lowers severity" as a general principle | same as the proposal's P1 clause, generalized to every tier | Planning decision D4 (the general form is adopted) |
| A: purpose test (a P1/P2 omission names the AC, contract or plan commitment it leaves unmet) | better, blocked by no rule; it is a concrete form of the proposal's in-intent autonomy guard | Planning decision D2 |
| A: four-verdict inventory kept in the review output | no better: it adds review-record volume, and the existing review envelope carries findings only (exceptions-only report is the moonshot's own trim) | material only |
| A/loose: calibration examples in guidance | better, blocked by no rule; the December examples give real anchors | Planning decision D4 (calibration examples in `review-loop.md`) |
| B: plan-time omission probes | lacked context: `plan.md` verification plan and `tasks.md` `_Exit-Check:` already carry per-task checks; adding mandatory probes changes `spec-plan`/`spec-tasks`, outside the proposal's owned scope | material only; noted as a possible follow-up, not proposed |
| C: deferral cites the deferred item and stays open until closed | equivalent to the proposal's Item 4 carry-forward | already in design §1 |
| C: optional closure wave | no better: wave scheduling stays the orchestrator's judgment (`spec-orchestrate`); no rule gap evidenced | material only |
| D: predicted footprint diff | rule-forced/known: the proposal's Non-Goals reject `_Boundary:` diffing with recall evidence (68/187 directory prefixes, omissions inside modified tasks) | material only |
| E/F: adversarial two-phase or disclosure-blind grading | no better than A's ordering at this effort; F loses the in-intent reasons that Q2 needs | material only |
| Loose: mechanical deferral digest | lacked context: `## Wave handoffs` Item 4 already carries forward by contract; the reviewer reads the whole section | material only |
