---
id: TASKS-remark-link-autofix-boundary
spec: SPEC-remark-link-autofix-boundary
plan: PLAN-remark-link-autofix-boundary
---

# [TASKS-remark-link-autofix-boundary] Remark-aware markdown link autofix

- [ ] **Task 1**: Red engine and rule tests, then the remark-store skip in the `RULE-markdown-link` check and fix
  - **_Boundary**: `packages/devkit/src/devkit_agt/features/rules/services/builtins/markdown_link/rule.py`, `packages/devkit/src/devkit_agt/features/rules/services/builtins/markdown_link/tests/test_rule.py`
  - _Requirements: AC-01, AC-02, AC-03_
  - **Verification**: `uv run pytest packages/devkit/src/devkit_agt/features/rules/services/builtins/markdown_link/tests`
- [ ] **Task 2**: devkit-docs parity test of the path-rule copy against `in_remark_store`
  - **_Boundary**: `packages/devkit-docs/tests/unit/features/documents/test_remark_store_parity.py`
  - _Requirements: AC-04_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/unit/features/documents/test_remark_store_parity.py`
- [ ] **Task 3**: Living Spec, reference and guide edits
  - **_Boundary**: `docs/capabilities/documents/CAP-DOCS-volatile-remarks.md`, `docs/development/reference/rules.md`, `packages/devkit/src/devkit_agt/features/rules/services/builtins/markdown_link/guide.md`
  - _Requirements: AC-05_
  - **Verification**: `uv run devkit rules check`
