---
id: TASKS-adaptive-docs-followups
spec: SPEC-adaptive-docs-followups
plan: PLAN-adaptive-docs-followups
---

# Task Breakdown: `SPEC-adaptive-docs-followups` Move adaptive-only document facts to the docs bundle

## Phase 1: Implementation
- [ ] **Task 1.1**: State the three facts in `living-spec-writing` and point the adaptive-dev and spec references at it, with their tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/living-spec-writing.md`, `packages/devkit-docs/tests/integration/bundles/docs/test_formal_doc_checkpoints_guidance.py`, `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/skills/adaptive-dev/references/documents.md`, `packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev_documents.py`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-sync/references/formal-documents.md`, `packages/devkit-spec/tests/integration/bundles/spec/test_formal_document_lifecycle_guidance.py`, `.devkit/managed/docs/instructions/living-spec-writing.md` (sync output), `.devkit/managed/spec/skills/spec-sync/references/formal-documents.md` (sync output), `docs/capabilities/documents/CAP-DOCS-documentation-ownership.md`
  - _Requirements: AC-01, AC-02, AC-03_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/integration/bundles/docs/test_formal_doc_checkpoints_guidance.py packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev_documents.py packages/devkit-spec/tests/integration/bundles/spec/test_formal_document_lifecycle_guidance.py`
- [ ] **Task 1.2**: Move the approach guide assertions out of the devkit-docs formal lifecycle harness into each approach's e2e module
  - **_Boundary**: `packages/devkit-docs/tests/support/docs_support/formal_lifecycle.py`, `packages/devkit-adaptive/tests/e2e/bundles/adaptive_dev/test_formal_document_lifecycle_scenarios.py`, `packages/devkit-spec/tests/e2e/bundles/spec/test_formal_document_lifecycle_scenarios.py`
  - _Requirements: AC-04_
  - **Verification**: `uv run pytest packages/devkit-adaptive/tests/e2e/bundles/adaptive_dev/test_formal_document_lifecycle_scenarios.py packages/devkit-spec/tests/e2e/bundles/spec/test_formal_document_lifecycle_scenarios.py`
- [ ] **Task 1.3**: Close the three source feedback records
  - **_Boundary**: `specs/2026-12/20261210-adaptive-docs-alignment/feedback/retirement-pointer-decision-reading.md`, `specs/2026-12/20261210-adaptive-docs-alignment/feedback/support-provenance-facts-lack-docs-owner.md`, `specs/2026-12/20261210-adaptive-docs-alignment/feedback/formal-lifecycle-harness-pins-adaptive-wording.md`
  - _Requirements: AC-05_
  - **Verification**: `uv run devkit rules check specs/2026-12/20261210-adaptive-docs-alignment/feedback`
