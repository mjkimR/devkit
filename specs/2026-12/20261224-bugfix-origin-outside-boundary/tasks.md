---
id: TASKS-bugfix-origin-outside-boundary
spec: SPEC-bugfix-origin-outside-boundary
plan: PLAN-bugfix-origin-outside-boundary
---

# Task Breakdown: `SPEC-bugfix-origin-outside-boundary` Route a bugfix origin outside the boundary

- [ ] **Task 1**: Name the routes for an origin outside the boundary in `fix-verify` and test the guidance
  - **_Boundary**: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-specify/references/bugfix.md`, `packages/devkit-development/tests/integration/bundles/spec/test_bugfix_cause_guidance.py`, `docs/capabilities/delivery/CAP-DLV-delivery-workflows.md`
  - _Requirements: AC-01, AC-02_
  - **Verification**: `uv run pytest packages/devkit-development/tests/integration/bundles/spec/test_bugfix_cause_guidance.py`
- [ ] **Task 2**: Add removed, skipped and weakened tests to the loosened-check rule and test the guidance
  - **_Boundary**: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-review/SKILL.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/adaptive/roles/reviewer.md`, `packages/devkit-development/tests/integration/bundles/spec/test_loosened_check_guidance.py`, `docs/capabilities/delivery/`
  - _Requirements: AC-03_
  - **Verification**: `uv run pytest packages/devkit-development/tests/integration/bundles/spec/test_loosened_check_guidance.py`
- [ ] **Task 3**: Refresh the synchronized assets
  - **_Boundary**: `.devkit/installation.json` (sync output)
  - _Requirements: AC-01, AC-03_
  - **Verification**: `uv run devkit sync --check` and `uv run devkit rules check`
