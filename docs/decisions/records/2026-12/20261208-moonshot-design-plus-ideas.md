---
id: ADR-moonshot-design-plus-ideas
title: Moonshot returns a design plus open ideas
summary: "For moonshot runs in Planning, we ask for at least one complete alternative design plus any further alternatives, variants or ideas with no upper limit, to keep promising ideas from being cut by a count, accepting longer returns to classify."
proposal: SPEC-remove-overall-refactor
supersedes: [ADR-brief-only-moonshot-subagent]
status: accepted
created_at: 2026-12-08
---

# [ADR-moonshot-design-plus-ideas] Moonshot returns a design plus open ideas

## 1. Context & Problem Statement

`moonshot` returns one alternative design (`ADR-brief-only-moonshot-subagent`). A designer working from the brief
alone often sees further alternatives, variants or partial ideas; a one-design return drops them before the Planning
runner can classify them.

## 2. Decision Drivers

- No promising idea is cut by a count limit.
- At least one design stays complete enough to compare with the Planning design.
- Brief-only isolation and divergence routing stay as they are.

## 3. Considered Options

- **Keep one design**: shortest return, but further ideas are lost.
- **A fixed count**: more coverage, but the count is arbitrary and forces filler or cuts.
- **At least one design plus open ideas** (selected): keeps every idea worth raising; returns get longer to classify.

## 4. Decision Outcome

We decided that `moonshot` returns at least one complete design plus open ideas, because it keeps every idea worth
raising while one complete design still anchors the comparison.

- `moonshot` returns at least one complete alternative design and any further alternatives, variants or loose ideas
  worth raising, with no upper limit, each with its assumptions. → `CAP-DIST-agent-projections#moonshot-subagent`
  (MUST)
- The Planning runner classifies and routes the divergences of each returned design and each idea by the existing
  classes. → `CAP-DLV-proposal-planning#divergence-routing` (MUST)
- Brief-only isolation, the host table and the fixed limit are unchanged.

Supersedes in part `ADR-brief-only-moonshot-subagent`: the statement that `moonshot` returns one alternative design and
its assumptions.

## 5. Consequences

- **Positive**: ideas beyond one design reach the Planning runner.
- **Negative / Risks**: longer returns and more divergences to classify per run.
- **Follow-ups**: none.

## 6. Confirmation

- `packages/devkit-docs/tests/integration/bundles/docs/test_moonshot_subagent.py` (the new return).
- The restating IDs of Decision Outcome, checked by `devkit rules check`.
