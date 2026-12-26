---
id: TASKS-feature-intent
spec: SPEC-feature-intent
plan: PLAN-feature-intent
---

# Task Breakdown: `SPEC-feature-intent` Record Intent for recurring feature trade-offs

- [x] **Task 1**: Ship the instruction and template, with the two rules their tests name
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/`, `packages/devkit-docs/tests/integration/bundles/docs/`, `docs/behavior/capabilities/documents/CAP-DOCS-document-model.md`, `docs/behavior/capabilities/documents/CAP-DOCS-docs-bundle.md`, `.devkit/installation.json` (sync output)
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/integration/bundles/docs`
- [x] **Task 2**: Route the record to its owner in the fact-type table of the capability and the instruction
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/living-spec-writing.md`, `packages/devkit-docs/tests/integration/bundles/docs/test_formal_doc_checkpoints_guidance.py`, `docs/behavior/capabilities/documents/CAP-DOCS-documentation-ownership.md`, `docs/reference/background/glossary.md`, `docs/reference/development/reference/docs.md`, `docs/decisions/records/2026-12/20261226-intent-records.md`
  - _Requirements: AC-06_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/integration/bundles/docs/test_formal_doc_checkpoints_guidance.py` and `uv run devkit rules check`
- [x] **Task 3**: Check the final text with fresh readers and correct it where they fail
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/intent-writing.md`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/templates/intent.md`, `specs/2026-12/20261226-feature-intent/plan.md`
  - _Requirements: AC-07_
  - **Verification**: the result and its limits in section 7 of `plan.md`
