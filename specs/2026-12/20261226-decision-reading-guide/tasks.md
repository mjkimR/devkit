---
id: TASKS-decision-reading-guide
spec: SPEC-decision-reading-guide
plan: PLAN-decision-reading-guide
---

# Task Breakdown for `SPEC-decision-reading-guide`

- [x] **Task 1** Check owner-only adoption through a planned intermediary.
  - **_Boundary**: `packages/devkit-docs/tests/integration/features/documents/test_choice_selection.py`
  - _Requirements: AC-03_
  - **Verification** Run the choice selection integration file.
- [x] **Task 2** Update upgrade, decision and roadmap examples and shipped guidance with tests.
  - **_Boundary**: `guides/INSTALL_GUIDE.md`, `docs/README.md`, `docs/work/roadmap/README.md`, `packages/devkit-docs/README.md`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/`, `packages/devkit-docs/src/devkit_docs/features/governance/usecases/steering_documents.py`, `packages/devkit-docs/tests/integration/bundles/docs/`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/settled-decisions.md`, `packages/devkit-development/tests/integration/bundles/`, `docs/behavior/capabilities/documents/CAP-DOCS-document-model.md`, `docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md`, `.devkit/installation.json` (sync output)
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05_
  - **Verification** Run both lookup examples, check the migration table, test rule and bundle wording and compare the capability and roadmap passages to their owners.
