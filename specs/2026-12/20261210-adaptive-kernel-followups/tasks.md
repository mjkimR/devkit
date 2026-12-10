---
id: TASKS-adaptive-kernel-followups
spec: SPEC-adaptive-kernel-followups
plan: PLAN-adaptive-kernel-followups
---

# Task Breakdown: `SPEC-adaptive-kernel-followups` Adaptive kernel follow-ups

- [x] **Task 1**: Name adaptive-dev's implementer role as the commit-authority example, with its test
  - **_Boundary**: `packages/devkit/src/devkit_agt/bundles/authoring/bundle/playbooks/skill-authoring/references/roles.md`, `packages/devkit/tests/integration/bundles/authoring/test_bundle.py`, `docs/capabilities/harness/CAP-HARN-agent-guidance.md`, `.devkit/installation.json` (sync output)
  - _Requirements: AC-01_
  - **Verification**: `just test devkit packages/devkit/tests/integration/bundles/authoring/test_bundle.py`
- [x] **Task 2**: Declare the `contract` marker in devkit-core's pytest configuration, with its configuration test and rule
  - **_Boundary**: `packages/devkit-core/pyproject.toml`, `packages/devkit-docs/tests/integration/package/test_pytest_configuration.py`, `docs/capabilities/documents/CAP-DOCS-contract-evidence.md`
  - _Requirements: AC-02, AC-03_
  - **Verification**: `just test docs packages/devkit-docs/tests/integration/package/test_pytest_configuration.py`, the smoke foundation stage from built wheels, `just smoke`
