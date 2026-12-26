---
id: TASKS-decision-system-adoption
spec: SPEC-decision-system-adoption
plan: PLAN-decision-system-adoption
---

# Task Breakdown: `SPEC-decision-system-adoption` Apply the decision system to devkit's own documents

- [x] **Task 1**: One owner of the recording lookup
  - **_Boundary**: `docs/system/domain/delivery/DOMAIN-feedback-lifecycle.md`, `docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md`
  - _Requirements: AC-01_
  - **Verification**: `uv run devkit rules check`
- [x] **Task 2**: Both rule kinds in the sweep and the marker texts
  - **_Boundary**: `bundles/devkit-essential/`, `packages/devkit-agt/src/devkit_agt/features/rules/usecases/rule_tests.py`, `packages/devkit-dist/pyproject.toml`, `libs/devkit-core/pyproject.toml`, `specs/2026-12/20261226-invariant-documents/feedback/capability-only-rule-reviews-outside-docs.md`, `.devkit/installation.json` (sync output)
  - _Requirements: AC-02_
  - **Verification**: `uv run pytest bundles/devkit-essential/tests/integration/bundles/essential/test_code_sweep.py`
- [x] **Task 3**: The lookup before two questions, and the claimed draft in its own section
  - **_Boundary**: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/`, `packages/devkit-development/tests/integration/bundles/spec/`, `docs/behavior/capabilities/harness/CAP-HARN-shared-code.md`, `docs/behavior/capabilities/delivery/CAP-DLV-backlog-and-milestones.md`, `docs/behavior/usecases/delivery/UC-plan-and-hand-off-a-proposal.md`, `docs/direction/invariants/delivery/`, `docs/decisions/records/`
  - _Requirements: AC-03, AC-04_
  - **Verification**: `uv run pytest packages/devkit-development/tests/integration/bundles/spec`
