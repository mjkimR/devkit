---
id: TASKS-fixed-guides
spec: SPEC-fixed-guides
plan: PLAN-fixed-guides
---

# Task Breakdown: `SPEC-fixed-guides` Manage common documentation guides and preserve local notes

## Phase 1: Implementation

- [x] **Task 1.1**: Deploy and protect guides. Retire seed digest writes.
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/base/`, `packages/devkit-dist/src/devkit_dist/features/`, `packages/devkit-dist/tests/`
  - _Requirements: AC-01, AC-02, AC-03_
  - **Verification**: Distribution tests.
- [x] **Task 1.2**: Publish and enforce guides. Remove comparison command.
  - **_Boundary**: `packages/devkit-docs/`, `.devkit/architecture.toml`, `.devkit/installation.json`
  - _Requirements: AC-01, AC-02, AC-03_
  - **Verification**: Docs and installed rule tests.
- [x] **Task 1.3**: Migrate notes and update contracts.
  - **_Boundary**: `docs/`, `guides/`, `packages/devkit-development/tests/`, `packages/devkit-agt/tests/`, `tools/devkit-dev/`
  - _Requirements: AC-01, AC-02, AC-03_
  - **Verification**: Repository checks and consumer smoke.
