---
id: TASKS-development-context-routing
spec: SPEC-development-context-routing
plan: PLAN-development-context-routing
---
# Tasks for `SPEC-development-context-routing`

## Implementation

- [x] **Task 1**: Compare obligations with delivered steps and check every witness, mutation and progress run.
  - **_Boundary**: `docs/direction/invariants/delivery/INV-development-context-verification.md`, `docs/direction/invariants/delivery/INV-development-context-verification/`, `packages/devkit-development/tests/integration/bundles/test_context_model.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06_
  - **Verification**: `uv run devkit docs model check INV-development-context-verification` and the model inventory test.
- [x] **Task 2**: Compare reviewed spans and their installation in both approaches, including mutation tests.
  - **_Boundary**: `packages/devkit-development/tests/integration/bundles/test_context_sources.py`, `packages/devkit-development/tests/support/spec_support/`, `packages/devkit-development/tests/e2e/bundles/adaptive_dev/test_installed_consumer.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-06_
  - **Verification**: Run both routing test modules, the wheel consumer and `just test-affected --base main --tier all`.
