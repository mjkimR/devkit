---
id: TASKS-adaptive-staged-work
spec: SPEC-adaptive-staged-work
plan: PLAN-adaptive-staged-work
---

# Task Breakdown: `SPEC-adaptive-staged-work` Staged large-work flow for adaptive development

## Phase 1: Implementation

- [x] **Task 1.1**: Batch sequence reference and entry pointer, with the reference-set and guidance tests
  - **_Boundary**: `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/skills/adaptive-dev/references/batch-sequence.md`, `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/skills/adaptive-dev/SKILL.md`, `packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev.py`, `packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev_kernel.py`, `docs/capabilities/delivery/CAP-DLV-adaptive-development.md`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-06_
  - **Verification**: `uv run pytest packages/devkit-adaptive/tests/integration/bundles -q`
- [x] **Task 1.2**: Tier and current-context pointer lines in the existing references and template, with tests
  - **_Boundary**: `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/skills/adaptive-dev/references/tiers.md`, `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/skills/adaptive-dev/references/current-context.md`, `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/templates/current-context.md`, `packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev_kernel.py`
  - _Requirements: AC-04, AC-05_
  - **Verification**: `uv run pytest packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev_kernel.py -q`
- [x] **Task 1.3**: Unchanged kernel boundary and command surface
  - **_Boundary**: `packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev_kernel.py`
  - _Requirements: AC-07_
  - **Verification**: `uv run devkit sync --check`; `git diff --stat 3fc38fedd -- packages/devkit-adaptive/src/devkit_adaptive/features/` (empty); `just test-affected --base 3fc38fedd`
