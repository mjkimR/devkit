---
id: TASKS-handoff-skips-remark-files
spec: SPEC-handoff-skips-remark-files
plan: PLAN-handoff-skips-remark-files
---

# [TASKS-handoff-skips-remark-files] Proposal handoff skips volatile remark files

- [x] **Task 1**: Regression test, then the remark-store skip in the handoff's candidate files
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/features/proposals/services/rewrite.py`, `packages/devkit-spec/tests/integration/features/proposals/test_proposal_handoff.py`, `docs/capabilities/documents/CAP-DOCS-volatile-remarks.md`, `specs/2026-12/20261209-volatile-remarks-store/feedback/handoff-rewrites-remark-files.md`, `docs/capabilities/delivery/CAP-DLV-proposal-handoff.md` (scope extension: restates CAP-DLV-proposal-handoff#rewriting, whose section 4.3 lists the files the handoff leaves unscanned and now names the remark stores)
  - _Requirements: AC-01, AC-02_
  - **Verification**: `uv run pytest packages/devkit-spec/tests/integration/features/proposals/test_proposal_handoff.py`
