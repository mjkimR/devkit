---
id: TASKS-maintenance-sweep-checklists
spec: SPEC-maintenance-sweep-checklists
plan: PLAN-maintenance-sweep-checklists
---

# Task Breakdown: `SPEC-maintenance-sweep-checklists` Extend the maintenance sweep checklists

## Phase 1: Implementation

- [ ] **Task 1.1**: Extend the sweep router and checklists with the CLI surface area, and update their tests
  - **_Boundary**: `packages/devkit-catalog/src/devkit_catalog/maintenance/bundle/playbooks/sweep/`, `packages/devkit-catalog/tests/integration/bundles/test_sweep_playbook.py`, `packages/devkit-catalog/tests/integration/bundles/test_bundles.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-07_
  - **Verification**: `uv run pytest packages/devkit-catalog/tests/integration/bundles`
- [ ] **Task 1.2**: Describe the five areas and the new cap in the Living Spec, README and install guide
  - **_Boundary**: `docs/capabilities/delivery/CAP-DLV-maintenance-sweep.md`, `docs/usecases/governance/UC-run-a-maintenance-sweep.md`, `packages/devkit-catalog/README.md`, `guides/install/bundle-recommendations.md`
  - _Requirements: AC-08_
  - **Verification**: `uv run devkit rules check`
