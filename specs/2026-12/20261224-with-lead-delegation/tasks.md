---
id: TASKS-with-lead-delegation
spec: SPEC-with-lead-delegation
plan: PLAN-with-lead-delegation
---

# Task Breakdown: `SPEC-with-lead-delegation` Leads on request

## Phase 1: Implementation

- [ ] **Task 1**: Leads in the orchestration stance, the `orchestrate` skill and the `role-worker` contract, with tests
  and capability rules
  - **_Boundary**: `bundles/devkit-essential/`, `docs/capabilities/distribution/CAP-DIST-essential-bundle.md`, `docs/capabilities/distribution/CAP-DIST-agent-projections.md`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05_
  - **Verification**: `uv run pytest bundles/devkit-essential/tests`
- [ ] **Task 2**: The adaptive `lead` role, its delegation and continuity guidance, with tests and capability rules
  - **_Boundary**: `packages/devkit-development/`, `docs/capabilities/delivery/CAP-DLV-adaptive-development.md`
  - _Requirements: AC-02, AC-03, AC-06, AC-07, AC-08_
  - **Verification**: `uv run pytest packages/devkit-development/tests -k "adaptive or extensions or plan"`
- [ ] **Task 3**: The decision record, the remaining documents that list or count kernel roles and the projected assets
  - **_Boundary**: `docs/`, `.devkit/`, `.claude/`, `.agents/`, `.codex/`
  - _Requirements: AC-06_
  - **Verification**: `uv run devkit sync --check`, `uv run devkit rules check`
