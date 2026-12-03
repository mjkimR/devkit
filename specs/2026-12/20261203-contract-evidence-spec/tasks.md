---
id: TASKS-contract-evidence-spec
spec: SPEC-contract-evidence-spec
plan: PLAN-contract-evidence-spec
---

# Task Breakdown: `SPEC-contract-evidence-spec` Contract evidence backfill for devkit-spec and devkit-adaptive tests

## Phase 1: Tagging

- [x] **Task 1.1**: Tag G1: devkit-adaptive tests, in-source rule tests, governance, package and unit tests
  - **_Boundary**: `packages/devkit-adaptive/tests/`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules/proposal_boundaries/tests/`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules/reconcile_contract/tests/`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules/spec_lifecycle/tests/`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules/spec_progress/tests/`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules/task_coverage/tests/`, `packages/devkit-spec/tests/integration/features/governance/`, `packages/devkit-spec/tests/integration/package/`, `packages/devkit-spec/tests/unit/`, `.devkit/installation.json` (sync output)
  - _Requirements: AC-01, AC-02_
  - **Verification**: `uv run pytest --collect-only -q packages/devkit-adaptive/tests packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules packages/devkit-spec/tests/integration/features/governance packages/devkit-spec/tests/integration/package packages/devkit-spec/tests/unit`
- [x] **Task 1.2**: Tag G2: spec bundle guidance tests
  - **_Boundary**: `packages/devkit-spec/tests/integration/bundles/spec/`
  - _Requirements: AC-01, AC-02_
  - **Verification**: `uv run pytest --collect-only -q packages/devkit-spec/tests/integration/bundles/spec`
- [x] **Task 1.3**: Tag G3: proposal tests
  - **_Boundary**: `packages/devkit-spec/tests/integration/features/proposals/`
  - _Requirements: AC-01, AC-02_
  - **Verification**: `uv run pytest --collect-only -q packages/devkit-spec/tests/integration/features/proposals`
- [x] **Task 1.4**: Tag G4: E2E, delivery and policy tests
  - **_Boundary**: `packages/devkit-spec/tests/e2e/`, `packages/devkit-spec/tests/integration/features/delivery/`, `packages/devkit-spec/tests/integration/features/policy/`
  - _Requirements: AC-01, AC-02_
  - **Verification**: `uv run pytest --collect-only -q packages/devkit-spec/tests/e2e packages/devkit-spec/tests/integration/features/delivery packages/devkit-spec/tests/integration/features/policy`
- [x] **Task 1.5**: Tag G5: scope, worker and entrypoints tests
  - **_Boundary**: `packages/devkit-spec/tests/integration/features/scope/`, `packages/devkit-spec/tests/integration/features/worker/`, `packages/devkit-spec/tests/integration/features/entrypoints/`
  - _Requirements: AC-01, AC-02_
  - **Verification**: `uv run pytest --collect-only -q packages/devkit-spec/tests/integration/features/scope packages/devkit-spec/tests/integration/features/worker packages/devkit-spec/tests/integration/features/entrypoints`

## Phase 2: Review and report

- [x] **Task 2.1**: Review the tagged pairs by sample, remove any marker that fails the backfill criteria, and measure the evidence before and after
  - **_Boundary**: `specs/2026-12/20261203-contract-evidence-spec/`
  - _Requirements: AC-03, AC-04_
  - **Verification**: `uv run devkit docs evidence --area delivery -n 0 --format json && uv run devkit docs evidence --area governance -n 0 --format json`
