---
id: TASKS-maintenance-sweep
spec: SPEC-maintenance-sweep
plan: PLAN-maintenance-sweep
---

# Task Breakdown: `SPEC-maintenance-sweep` Consolidate maintenance playbooks into a checklist sweep

## Phase 1: Implementation

- [x] **Task 1.1**: Replace the five maintenance playbooks with the `sweep` playbook and its four checklists
  - **_Boundary**: `packages/devkit-catalog/src/devkit_catalog/maintenance/bundle/`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-07, AC-08_
  - **Verification**: `uv run pytest packages/devkit-catalog/tests/integration/bundles`
- [x] **Task 1.2**: Update the catalog tests, README and install guide for the sweep
  - **_Boundary**: `packages/devkit-catalog/tests/integration/bundles/`, `packages/devkit-catalog/README.md`, `guides/install/bundle-recommendations.md`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-07, AC-08_
  - **Verification**: `uv run pytest packages/devkit-catalog/tests/integration/bundles`
- [x] **Task 1.3**: Point spec guidance and coupled tests at the sweep
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/milestone-completion.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/classification.md`, `packages/devkit-spec/tests/integration/bundles/spec/test_milestone_completion_guidance.py`, `packages/devkit-spec/tests/integration/bundles/spec/test_playbook_discovery_guidance.py`, `packages/devkit/tests/e2e/package/test_affected_tests.py`, `packages/devkit/tests/e2e/features/isolated_execution/test_lifecycle.py`, `.devkit/installation.json` (sync output)
  - _Requirements: AC-09_
  - **Verification**: `uv run pytest packages/devkit-spec/tests/integration/bundles/spec/test_milestone_completion_guidance.py packages/devkit-spec/tests/integration/bundles/spec/test_playbook_discovery_guidance.py`
- [x] **Task 1.4**: Consolidate the Living Spec into one sweep capability, use case and decision
  - **_Boundary**: `docs/capabilities/`, `docs/usecases/`, `docs/decisions/2026-11/`, `docs/decisions/2026-12/20261210-maintenance-sweep.md`, `docs/_archive/`, `docs/architecture/ARCH-04-delivery-strategy.md`, `docs/architecture/ARCH-05-2-components.md`, `docs/roadmap/` (only the Living Spec status simplification milestone), `docs/steering/glossary.md`, `docs/decisions/2026-12/20261208-remove-overall-refactor.md` (scope extension: ADR-maintenance-sweep supersedes its review-refactor and performance-pass clauses in part, so it carries the matching pointer), `docs/decisions/2026-12/20261209-retire-host-less-topology.md` (scope extension: reference repair of its unattended-stop trace from the retired CAP-DLV-performance-pass to CAP-DLV-maintenance-sweep#entry), `docs/decisions/2026-12/20261207-bare-planned-markers.md` (scope extension: reference repair of its retired CAP-DLV-drift-reconciliation citation to CAP-DLV-maintenance-sweep), `docs/decisions/2026-12/20261207-opt-in-contract-links.md` (scope extension: reference repair of its drift clause to CAP-DLV-maintenance-sweep#docs-drift-without-spec)
  - _Requirements: AC-10_
  - **Verification**: `uv run devkit rules check`
