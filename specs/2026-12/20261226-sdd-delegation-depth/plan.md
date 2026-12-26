---
id: PLAN-sdd-delegation-depth
spec: SPEC-sdd-delegation-depth
---

# Technical plan for `SPEC-sdd-delegation-depth`

## 1. Constitution & Invariant Review

- AC-01. The user in this task removed the fixed SDD ceiling. Partially supersede only the deepest chain
  in `ADR-spec-worktree-orchestrator` §4 and its retention in `ADR-orchestration-stance-as-docs-skill` §4.
  Reflect it in `ARCH-04-delivery-strategy` §5 and `CAP-HARN-agent-guidance#orchestration-stance-as-base`.
- AC-02. Preserve the rest of both §4 decisions, including one owner and leaf limits, and
  `CAP-DLV-delivery-roles#read-only-lens-batch`. Neither affected capability lists an invariant document.
- AC-03. Read §4 of `ADR-leads-on-request` as revised by `ADR-orchestrate-fewer-limits`,
  `ADR-active-orchestrate-delegation` and `ADR-adaptive-host-discretion`. Leave their entries unchanged.

## 2. Architecture Overview & Impact

For US-1, put the common rule in `spec-delegate` where both activities dispatch. Use document discovery as the
example. For US-2, retain the direct wave example and the sibling lens requirement in both worker contracts.
Existing support checks and records still belong to the activity owner. An unavailable nested call retains its
existing fallback. There is no executable depth counter to migrate.

`CAP-DLV-delivery-roles` owns the dispatch boundary, the harness capability owns the stance reference and
the architecture records the permitted structure. Review those texts against the shipped bundle. With only
instructions and their integration assertions changing, no storage, algorithm, interface, dependency, domain
identity, failure code or recovery action changes. No design, domain or operations document needs revision.

## 6. Verification & Test Plan

- AC-01 and AC-02. Run the three guidance integration modules in Task 1. Compare the count of fixed
  "Limit delegation to Host" directives in the wave source at fbae2459600d6c3be18d566693a6876f27fb9ffe
  (one) and at the changed head (zero). Check positive permission and boundary assertions together.
- AC-03. Inspect the range for unchanged Essential and Adaptive sources. Run `uv run devkit sync --check`
  and `uv run devkit rules check --ci --base main`. Check the reciprocal decisions and the delegation Intent.
- Run `just lint-check`, `just check`, `just test-affected --base main` and applicable E2E. Reuse results only
  for unchanged inputs. The Host's supplemental discovery comparison sets no acceptance threshold.
