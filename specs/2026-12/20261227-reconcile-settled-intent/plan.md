---
id: PLAN-reconcile-settled-intent
spec: SPEC-reconcile-settled-intent
---

# Technical Plan: `SPEC-reconcile-settled-intent` Resolve documentation drift from settled intent

## 1. Constitution & Invariant Review

- AC-01 and AC-02 follow the project owner's instruction in this task. Replace only the human arbitration requirement
  in `ADR-dual-source-of-truth-and-periodic-reconciliation` §4 by ADR before changing the checklist.
  Keep `CAP-DOCS-documentation-ownership` §3.1.1 and `CAP-DLV-delivery-workflows#drift-repaired-without-a-question`.
- AC-03 preserves `ADR-essential-delegation-package` §4 and `CAP-DLV-maintenance-sweep#one-decision-round`.
  No change to `INV-request-ownership` or `ARCH-04-delivery-strategy` §2.3.

## 2. Architecture Overview & Impact

- US-1 uses one shared Intent record with adoption at documentation ownership and both development entries.
  This makes the answer discoverable without duplicating the rule or prescribing a lookup procedure for Adaptive.
- US-2 uses the same priority in the sweep capability and a self-contained instruction in the docs drift checklist.
  Extend the existing checklist test to cover the recommendation and the limits on asking.
- The router and run protocol keep the report format, finding states and recovery steps. No design, domain,
  operations or architecture change follows from the checklist wording. Distribution and invocation stay as
  described in `ARCH-05-2-components`.

## 6. Verification & Test Plan

- AC-01 and AC-02. Compare the two settled examples and one ambiguous case against the decision.
  At scaffold 534e6ffa the checklist asks who is right even for both settled cases.
  Verify the record by subject and owner with `uv run devkit docs choices` in sdd and adaptive modes.
- AC-03. Run the sweep integration module and check pending findings, one round and no application against the router.
  Do not invoke a sweep.
- Run `uv run devkit rules check`, `uv run devkit sync --check`, `just lint-check`, `just check`
  and `just test-affected -- -n 4` with the automatic fallback intact.
