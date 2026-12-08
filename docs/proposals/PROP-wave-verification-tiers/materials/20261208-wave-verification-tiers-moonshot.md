---
id: MAT-wave-verification-tiers-moonshot
created_at: 2026-12-08
---

# [MAT-wave-verification-tiers-moonshot] Moonshot designs for tiered wave verification

Brief: goal and success outcomes in Planning's words, the hard invariants and the five settled decisions as
constraints, without rationale, repository content or contract paths. Host status: native.

## Return (condensed, its own words kept where load-bearing)

**Design A (ambitious), "Red Ledger + Cone-Sharded Boundary"**

1. Red Ledger: one machine-readable plan artifact written before dispatch. Each entry: test ID, owning task ("red
   until T-xx") or "outside later scopes, recorded at handoff", an expected failure fingerprint (test ID, error class,
   hash of the first failing assertion) and the wave that may clear it. Boundary gate: observed failures are a subset
   of the ledger and each fingerprint matches; a ledger test failing for a different reason is a new failure. New
   failures are attributed by intersecting the test's dependency cone with each leaf's write scope. The ledger only
   shrinks and must be empty at the final wave. Each leaf brief carries its ledger slice, marked do-not-fix unless it
   owns the clearing task.
2. Leaf-owned scope checks plus a cross-cone-only boundary: leaves run lint, types and unit/integration tests whose
   cone lies inside their scope before stopping; the boundary runs whole-program types (incremental), lint on changed
   files and affected tests spanning two or more scopes, sharded across short-lived check leaves.
3. Snapshot-isolated checking: check the boundary commit in a newly created local worktree.
   Assumptions: stable test IDs, an approximable test-to-file dependency map, incremental type checker, shardable
   runner with machine-readable results.
   Gap it named: removing an API in wave k also breaks the type check for callers; either extend the ledger to type and
   lint diagnostics keyed by file, symbol and rule code (needs a decision), or prefer A1.

**Variants**: A1 contract-last ordering (expand, migrate, contract) so most broken-by-design plans stay green with no
shim; A2 content-hash result caching between waves (never at the final wave); A3 per-leaf worktrees merged by the
orchestrator; A4 brief compiler: briefs generated from plan rows, plus one explorer leaf building a shared code map.

**Ideas**: plan lint flagging leaves over one module or about ten files; derive leaf count from a partition of the
file-ownership graph; wrong-agent guard rejecting a leaf diff that touches a ledger test it does not own; record
per-boundary check time against leaf time in the handoff; pre-warm the final suite during the last wave.

**Dropped by the moonshot**: speculative release after lint and types only (conflicts with settled decision 1); e2e
only at the end even for added e2e (conflicts with decision 1).

## Classification against the Planning design

| # | Divergence | Class | Route |
| --- | --- | --- | --- |
| 1 | Fingerprinted ledger (reason must match) | lacked context: the final complete run and the trust-based orchestration stance already bound the risk; a new artifact and gate cost more | counted |
| 2 | Dependency-cone attribution naming a leaf | lacked context: union attribution (step 4) and literal boundaries already attribute | counted |
| 3 | Leaves self-check their scope before stopping | lacked context: leaves already run permitted read-only checks | counted |
| 4 | Sharded read-only check leaves at the boundary | genuinely better, no rule blocks (settled decision 4 asks for delegated checks) | adopted: **Tiered wave release** draft and spec-orchestrate step 5 |
| 5 | Snapshot-isolated check worktree | no better: checks run after every writer stops, so no concurrent edits exist | counted |
| 6 | Red extended to type, lint and rule diagnostics | genuinely different, blocked by the commit gate's rules check and the committed-handoff recovery model | raised: question q2 |
| 7 | A1 expand, migrate, contract ordering | genuinely better, no rule blocks | adopted: spec-tasks guidance |
| 8 | A2 content-hash caching | no better: affected selection already skips unchanged cones | counted |
| 9 | A3 per-leaf worktrees | no better: `ADR-spec-worktree-orchestrator` chose one checkout per activity; merge cost per leaf | counted |
| 10 | A4 shared exploration map from one explorer leaf | genuinely better, no rule blocks (decision 4 delegates exploration) | adopted: spec-orchestrate step 3 |
| 11 | A4 brief compiler | no better: briefs are already composed from tasks.md rows by spec-delegate | counted |
| 12 | Plan lint on leaf size, ownership-graph partition | no better: a new gate where judgment suffices | counted |
| 13 | Wrong-agent guard | lacked context: a listed test outside a leaf's boundary is already an outside-scope write | counted |
| 14 | Boundary timing in the handoff | no better: item 3 already records checks; timing adds procedure with no consumer | counted |
| 15 | Pre-warm the final suite | no better: no build step precedes the suites here | counted |

divergences 15, raised 1, adopted pending
