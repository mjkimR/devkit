---
id: TASKS-handoff-skips-remark-files
spec: SPEC-handoff-skips-remark-files
plan: PLAN-handoff-skips-remark-files
---

# [TASKS-handoff-skips-remark-files] Proposal handoff skips volatile remark files

- [ ] **Task 1**: Regression test, then the remark-store skip in the handoff's candidate files
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/features/proposals/services/rewrite.py`, `packages/devkit-spec/tests/integration/features/proposals/test_proposal_handoff.py`, `docs/capabilities/documents/CAP-DOCS-volatile-remarks.md`, `specs/2026-12/20261209-volatile-remarks-store/feedback/handoff-rewrites-remark-files.md`
  - _Requirements: AC-01, AC-02_
  - **Verification**: `uv run pytest packages/devkit-spec/tests/integration/features/proposals/test_proposal_handoff.py`
