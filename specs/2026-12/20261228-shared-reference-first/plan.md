---
id: PLAN-shared-reference-first
spec: SPEC-shared-reference-first
---

# Technical plan for `SPEC-shared-reference-first`

## 1. Constitution & Invariant Review

No conflict. The owner's request extends the decision in adaptive-evidence, Priority and Left open,
to both approaches (AC-01, AC-02) and separates experiments from tests (AC-03).
Keep the verification and discretion clauses of `ADR-adaptive-host-discretion` §4 (AC-03, AC-04)
and the pruning and retained result rules of `CAP-DLV-adaptive-development` (AC-04).
`INV-request-ownership` is unaffected because no backlog transition changes.

## 2. Architecture Overview & Impact

Use the shared development constitution to route optional experiments to one context document
shipped by the existing context asset (US-1, US-2). Keep the distinction from tests at the trigger.
Adaptive calls the same document when revisiting a choice. Its trial loop remains local.
`CAP-HARN-agent-guidance` owns the shared behavior. Preserve Adaptive rule links for its application.
Widen the existing Intent. Reuse the bundle tests' assert_rule helper and synced fixture.
The change only redistributes instructions. It changes no component boundary, persisted domain model,
command, operational procedure or design interface. No migration is required.

## 6. Verification & Test Plan

- AC-01, AC-02, AC-03 — check the common entry, shipped context and the decision cases in the bundle tests.
- AC-04 — check Adaptive routing and iteration in the kernel and installed asset tests.
- Run `uv run devkit sync --check`, `uv run devkit rules check`, `just lint-check`, `just check` and `just test-affected`.
