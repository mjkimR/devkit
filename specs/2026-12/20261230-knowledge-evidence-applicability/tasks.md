---
id: TASKS-knowledge-evidence-applicability
spec: SPEC-knowledge-evidence-applicability
plan: PLAN-knowledge-evidence-applicability
---


# Task Breakdown: `SPEC-knowledge-evidence-applicability` Assess evidence and applicability before reusing a Knowledge claim

## Phase 1: Implementation
- [x] **Task 1.1**: Guide writers and readers through evidence and transfer, with installed contract checks
  - **_Boundary**: packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/templates/knowledge.md, packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/knowledge-writing.md, packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/knowledge-usage.md, docs/behavior/capabilities/documents/CAP-DOCS-docs-bundle.md, packages/devkit-docs/tests/integration/bundles/docs/test_distribution.py, `.devkit/installation.json` (sync output), `packages/devkit-development/tests/support/spec_support/context_spans.tsv`, `packages/devkit-development/tests/support/spec_support/context_sources.py` (module docstring only)
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/integration/bundles/docs/test_distribution.py` and the source, model coverage and wheel checks in `PLAN-knowledge-evidence-applicability` §6.
