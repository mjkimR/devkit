---
id: PLAN-exec-pid-reuse
spec: SPEC-exec-pid-reuse
---

# [PLAN-exec-pid-reuse] Track current ownership within a phase

## 1. Constitution & Invariant Review

No conflicts. For `SPEC-exec-pid-reuse` AC-01 and AC-02 read `CAP-HARN-isolated-execution` §3 rules 4–5, 7 and §4 on identity and history. AC-03 and AC-04 also require rules 6 and 9 and `SPEC-async-e2e-verification` AC-12. Keep `ADR-isolated-test-runs` §4 ownership and `ADR-verification-execution-ownership` §4 synchronous worker verification.

## 2. Architecture Overview & Impact

The captured standard-library supervisor in `packages/devkit-agt/src/devkit_agt/features/isolated_execution/repositories/runtime.py` owns both scans. Use `runtime.py#same` for birth identity and `runtime.py#validate_group_leaders` before discovery. Keep OS absence checks separate from `features/worktree/usecases/lifecycle.py#_kill_group`, which kills and reaps. No new dependency. Architecture search for orphan, process group, PID reuse and isolated execution found no ownership change under `ARCH-05-2-components` §3.

The source owns this local algorithm. Clarify the distinction between retired and active identities under `CAP-HARN-isolated-execution` §3 rule 9. The retained fields, process identity definition and operator recovery stay unchanged, so no separate design, domain or operations update is needed.

## 4. Storage & State Management

Keep a history of observations independent of the active PID map. Use the same retirement and discovery on each scan. Retain the direct group until reap and fresh enumeration. For empty established groups check existence with signal zero. For missing ordinary PIDs check existence separately. A new birth disproves the former ordinary identity but needs independent ownership evidence. Keep validating established leaders until their groups retire.

## 5. Error Handling & Edge Cases

A missing snapshot alone cannot distinguish an orphan from a finished group. Only a definitive absence permits retirement. Keep waiting while a writer can still exist and fail closed on probe errors or conflicting established leaders. Keep unknown results ineligible for cleanup.

## 6. Verification & Test Plan

Run the spec's controlled replay on the unfixed test commit and fixed tree. Compare terminal outcomes, retained births and cancellation targets for unrelated reuse (AC-01), newly owned reuse (AC-02), delayed orphan discovery (AC-03) and ambiguity (AC-04). Run the isolated execution unit suite and lifecycle E2E for preservation. Run `just lint-check`, `just check` and `just test-affected` with its full fallback. Reuse results only for unchanged tested inputs.
