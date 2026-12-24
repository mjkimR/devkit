---
id: TASKS-bugfix-cause-and-check-loosening
spec: SPEC-bugfix-cause-and-check-loosening
plan: PLAN-bugfix-cause-and-check-loosening
---

# Task Breakdown: `SPEC-bugfix-cause-and-check-loosening` Confirm bugfix causes and verify loosened checks

- [x] **Task 1**: State the cause rule in both bugfix workflows, point `fix-verify` to it and test the guidance
  - **_Boundary**: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/workflows/`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-specify/references/bugfix.md`, `packages/devkit-development/tests/integration/bundles/spec/test_bugfix_cause_guidance.py`, `docs/capabilities/delivery/CAP-DLV-delivery-workflows.md`, `docs/decisions/2026-12/20261224-bugfix-cause-before-fix.md`
  - _Requirements: AC-01, AC-02, AC-03_
  - **Verification**: `uv run pytest packages/devkit-development/tests/integration/bundles/spec/test_bugfix_cause_guidance.py`
- [x] **Task 2**: State the loosened-check rule in `spec-review` and the adaptive reviewer role and test the guidance
  - **_Boundary**: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-review/SKILL.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/lens-fan-out.md` (scope extension: a split review must carry a named loosening), `packages/devkit-development/src/devkit_spec/bundles/development/bundle/adaptive/roles/reviewer.md`, `packages/devkit-development/tests/integration/bundles/spec/test_loosened_check_guidance.py`, `docs/capabilities/delivery/`, `docs/decisions/2026-12/20261224-verify-loosened-checks.md`
  - _Requirements: AC-04_
  - **Verification**: `uv run pytest packages/devkit-development/tests/integration/bundles/spec/test_loosened_check_guidance.py`
- [x] **Task 3**: Refresh the synchronized assets
  - **_Boundary**: `.devkit/installation.json` (sync output)
  - _Requirements: AC-01, AC-04_
  - **Verification**: `uv run devkit sync --check` and `uv run devkit rules check`
