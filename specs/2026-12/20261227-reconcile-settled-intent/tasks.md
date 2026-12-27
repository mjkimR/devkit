---
id: TASKS-reconcile-settled-intent
spec: SPEC-reconcile-settled-intent
plan: PLAN-reconcile-settled-intent
---

# Task Breakdown: `SPEC-reconcile-settled-intent` Resolve documentation drift from settled intent

## Phase 1: Implementation
- [ ] **Task 1.1**: Record the lasting decision and connect it to each affected entry.
  - **_Boundary**: `docs/decisions/records/2026-12/20261227-reconcile-settled-intent.md`, `docs/decisions/records/2026-10/20261007-dual-source-of-truth-and-periodic-reconciliation.md`, `docs/direction/intents/documents/documentation-drift.md`, `docs/behavior/capabilities/documents/CAP-DOCS-documentation-ownership.md`, `docs/behavior/capabilities/delivery/CAP-DLV-maintenance-sweep.md`, `docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md`, `docs/behavior/capabilities/delivery/CAP-DLV-adaptive-development.md`
  - _Requirements: AC-01, AC-02, AC-03_
  - **Verification**: `uv run devkit docs choices --subject documentation-drift --text` and owner queries in both modes.
- [ ] **Task 1.2**: Distinguish intent from disposition in the sweep checklist and its integration tests.
  - **_Boundary**: `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/code-sweep/references/docs-drift.md`, `bundles/devkit-essential/tests/integration/bundles/essential/test_code_sweep.py`
  - _Requirements: AC-01, AC-02, AC-03_
  - **Verification**: `uv run pytest bundles/devkit-essential/tests/integration/bundles/essential/test_code_sweep.py`
