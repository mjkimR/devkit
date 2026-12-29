---
id: TASKS-knowledge-curation
spec: SPEC-knowledge-curation
plan: PLAN-knowledge-curation
---

# Tasks for `SPEC-knowledge-curation`

## Implementation and verification

- [x] **Task 1** Ship docs-only lookup and writing instructions with committed retrieval examples
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/`, `packages/devkit-docs/tests/integration/bundles/docs/`, `docs/behavior/capabilities/documents/CAP-DOCS-docs-bundle.md`, `.devkit/installation.json` (sync output)
  - _Requirements: AC-01, AC-02, AC-03_
  - **Verification** Run `uv run pytest packages/devkit-docs/tests/integration/bundles/docs`.
- [x] **Task 2** Route the shared question and Scout assignment and verify the installed guidance
  - **_Boundary**: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/`, `packages/devkit-development/tests/integration/bundles/`, `packages/devkit-development/tests/support/spec_support/`, `packages/devkit-development/tests/e2e/bundles/adaptive_dev/test_installed_consumer.py`, `docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md`
  - _Requirements: AC-01, AC-02, AC-03_
  - **Verification** Run `uv run pytest packages/devkit-development/tests/integration/bundles packages/devkit-development/tests/e2e/bundles/adaptive_dev/test_installed_consumer.py` and plan §6.
