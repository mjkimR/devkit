---
id: TASKS-knowledge-retrieval
spec: SPEC-knowledge-retrieval
plan: PLAN-knowledge-retrieval
---

# Task Breakdown: `SPEC-knowledge-retrieval` Find knowledge by symptom, term and topic

## Phase 1: Implementation
- [x] **Task 1**: Project current senses and provide topic and spelling lists with integration tests
  - **_Boundary**: packages/devkit-docs/src/devkit_docs/cli.py, packages/devkit-docs/src/devkit_docs/features/documents/, packages/devkit-docs/tests/integration/features/documents/
  - _Requirements: AC-02, AC-03, AC-04_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/integration/features/documents/test_knowledge_lookup.py`
- [x] **Task 2**: Rank the same senses, expand selected vocabulary and explain evidence with tests
  - **_Boundary**: packages/devkit-docs/src/devkit_docs/features/documents/, packages/devkit-docs/tests/unit/features/documents/, packages/devkit-docs/tests/integration/features/documents/, docs/behavior/capabilities/documents/, docs/behavior/capabilities/harness/CAP-HARN-command-mount.md, docs/behavior/usecases/documents/UC-find-the-right-documents.md, docs/reference/development/reference/docs.md, guides/MIGRATION.md
  - _Requirements: AC-01, AC-02, AC-03, AC-04_
  - **Verification**: `just test-affected --base main --tier all`
