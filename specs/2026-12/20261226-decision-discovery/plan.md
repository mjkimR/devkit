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

### Replay evidence

At `29566b65d` before asset edits and on this implementation, the same in-process Click probe parsed
the three assets and patched the loader used by SearchIndex. For each asset it ran each question with
`--namespace global --limit 0` and retried with “adaptive orchestration”. A constant-vector stand-in
simulated an available model. The other loader raised ModelNotFoundError. This measures attempted loads,
not dense ranking quality. For each language both path variants gave the same results.

| Query | Model | Previous calls per case | Delivered calls per case | Delivered hits, initial and retry |
| --- | --- | --- | --- | --- |
| English | absent | 6 | 0 | 178, 56 |
| English | available | 6 | 0 | 178, 56 |
| Korean | absent | 6 | 0 | 0, 56 |
| Korean | available | 6 | 0 | 0, 56 |

In all eight runs both versions reached the two delegation records when given the Adaptive owner.
The delivered capability listing also identified that owner independently of the words or file. The shared
path alone added only a guidance owner with no choices. The subject exposed both costs and scopes.
The original steps left two uncovered cases in the shop replay after a miss without a pending question.
Neither unadopted clause reached the brief by those commands. The area lookup now finds the shop record.
Reading summaries and the matching situation and basis catches both variants. The resulting instruction for
each is “Allow late cancellation without a fee before dispatch, per ADR-late-cancellation §Decision.”
The fixtures check retrieval. The following checks of applicability were manual.

### Ordinary SDD brief used for both languages and both path variants

**Purpose.** People can make small fixes under the terms of the entry they chose. Check the combined
effect of adding a delegate field and validating its contents, and check the proposed Planning brief.

**Do not re-ask.**

- The Adaptive Host can make the fix itself or delegate it, accepting less uniform runs. Method and nesting
  remain open. Keep required checks and truthful reporting. See `ADR-adaptive-host-discretion` §4,
  `SPEC-adaptive-shared-worktree` §1 and `global/intent/adaptive-delegation` Priority.
  Name governing documents when delegating under `CAP-DLV-adaptive-development#governing-documents`.
- Explicit `/orchestrate` with subagents and no tighter limit hands off the fix and its test together,
  accepting extra time and tokens. A single trivial action remains discretionary only when the brief costs
  more and no independent check or delegation is required. See `ADR-active-orchestrate-delegation` §4,
  `CAP-DIST-essential-bundle#active-delegation` and `CAP-DIST-essential-bundle#unit-size`.
- Keep rationale and sources out of the `moonshot` brief. Pass the constraints in the planner's words
  under `CAP-DLV-proposal-planning#moonshot-brief`. Wording is open.

### Application

Both versions allowed the correct direct and delegated outcomes when the sources were supplied. No incorrect
application was observed. Using just the brief and its sources, requiring a nonempty delegate rejects direct
work, even if adding the field alone looks harmless. Accepting an empty field preserves both options.
Adding rationale or sources to the Planning exception fails. The incoming references to
`ADR-adaptive-kernel-recast` identify three partial replacements. Installation and leads do not repeal
document naming. `ADR-adaptive-host-discretion` §4 removes the nesting ban and fixed reviewer check only
for those clauses. An unreadable replacement leaves its effect open. A stale citation or missing owner
cannot clear that gap. A checked negative for the shared path is limited to the empty declared choices of
`CAP-HARN-agent-guidance` checked by owner. The shop fixture's later Situation excludes dispatched orders.
