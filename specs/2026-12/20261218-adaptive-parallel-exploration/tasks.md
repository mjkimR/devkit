---
id: TASKS-adaptive-parallel-exploration
spec: SPEC-adaptive-parallel-exploration
plan: PLAN-adaptive-parallel-exploration
---

# Task Breakdown for `SPEC-adaptive-parallel-exploration`

## Phase 1: Implementation

- [ ] **Task 1.1**: Route competing trials through direct assignments and independent selection. Test guidance order and exercise PE1–PE5.
  - **_Boundary**: `packages/devkit-adaptive/`, `docs/capabilities/delivery/CAP-DLV-adaptive-development.md`, `docs/usecases/delivery/UC-advance-an-idea.md`, `docs/decisions/2026-12/20261218-adaptive-trial-selection.md`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06_
  - **Verification**: `uv run pytest packages/devkit-adaptive/tests/integration/bundles` and the scenario checks in `PLAN-adaptive-parallel-exploration`.
