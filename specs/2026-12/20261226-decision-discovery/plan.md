---
id: PLAN-decision-discovery
spec: SPEC-decision-discovery
---

# Technical Plan for `SPEC-decision-discovery`

## 1. Constitution & Invariant Review

`ADR-decision-discovery` §4 governs this change. Keep `ADR-decision-context` §4 and the distinction between
`ADR-adaptive-host-discretion` §4 and `ADR-active-orchestrate-delegation` §4. No conflict. At `29566b65d`
both owners still declare no choices. The extra accepted decision changes the hit count without changing the
premise of `MAT-decision-discovery-trace`. No screen or use case goal changes.

## 2. Architecture Overview & Impact

- US-1 and US-2 (AC-01, AC-02, AC-04). Keep one procedure in `context/settled-decisions.md` and point
  `spec-plan` to it. Start with effects and entry summaries, add path owners, and follow rules, choices, consumers
  and citations to original clauses. Check relevant Intent summaries before briefing, even without adoption.
  Use lexical mode for decision searches and retries in both assets and the independent docs instruction.
- US-3 (AC-02, AC-03). Check effects of combined edits against each applicable clause. Retain unchanged clauses
  across partial replacements. Bound a negative to sources actually checked. Keep source authority with
  `CAP-DOCS-documentation-ownership` and SDD lookup with `CAP-HARN-agent-guidance` per
  `PROP-decision-discovery-target`. Replace only the five draft traces in `ADR-decision-discovery`.
- At `29566b65d`, architecture searches for delegation, decision lookup, settled decisions, Intent records,
  embeddings and lexical search place ranking in `ARCH-05-2-components` and delegation in
  `ARCH-04-delivery-strategy` and `ARCH-04-2-delivery-policy`. No component, dependency, approval or role changes.
  Design keeps the graph and search interfaces and stores nothing. Domain retains the same authority over
  commitments. Operations keeps the action in `CAP-DOCS-documentation-ownership#missing-source`.
- Reuse `packages/devkit-development/tests/integration/bundles/test_settled_decisions_lookup.py#_run`
  for shop queries. Exercise the docs asset separately via Click because its bundle can run without development.
  Spy on `packages/devkit-dist/src/devkit_dist/features/search/services/index.py#load_embedder` in tests only.

## 5. Error Handling & Edge Cases

On incomplete pages or stale handles, retry or read directly. Preserve commitments through unresolved gaps.
Keep the complete choices listing for a pending question. Ordinary briefs carry section references. The
`moonshot` brief remains restricted to its own inputs.

## 6. Verification & Test Plan

Extract search commands from each asset before and after editing on this checkout. Cross both requests with
path presence and simulated model availability. Count loader calls on first search and retry, then compare
source clauses and test both versions of the delegate field. Exercise the shop cases, missing sources and
pagination with the integration tests in `TASKS-decision-discovery`. Run `just lint-check`, `just check`,
`just test-affected --base main`, relevant E2E, sync and rules checks. Recheck after changes.
