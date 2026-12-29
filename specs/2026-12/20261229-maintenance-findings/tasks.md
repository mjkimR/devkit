---
id: TASKS-maintenance-findings
spec: SPEC-maintenance-findings
plan: PLAN-maintenance-findings
---

# Task Breakdown: `SPEC-maintenance-findings` Apply the eleven maintenance sweep decisions

## Wave 1

- [ ] [T-01] Apply workspace file selection to individual shared sources and verify linked markers.
  - **_Boundary**: `packages/devkit-agt/src/devkit_agt/features/shared/repositories/source.py`, `packages/devkit-agt/tests/integration/features/shared/test_map.py`, `packages/devkit-agt/src/devkit_agt/bundles/harness/bundle/rules/shared_marker/tests/test_rule.py`
  - _Requirements: AC-01_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-agt/tests/integration/features/shared/test_map.py packages/devkit-agt/src/devkit_agt/bundles/harness/bundle/rules/shared_marker/tests_
- [ ] [T-02] Reuse analysis within one choices batch and require both unresolved references.
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/usecases/choices.py`, `packages/devkit-docs/src/devkit_docs/features/documents/services/choices.py`, `packages/devkit-docs/tests/integration/features/documents/test_choices.py`
  - _Requirements: AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-docs/tests/integration/features/documents/test_choices.py_
- [ ] [T-03] Verify the index, creation and remaining reference diagnostics.
  - **_Boundary**: `packages/devkit-docs/tests/integration/features/documents/test_index.py`, `packages/devkit-development/tests/integration/features/proposals/test_proposal_scaffold.py`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/document_reference/tests/test_rule.py`
  - _Requirements: AC-03_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-docs/tests/integration/features/documents/test_index.py packages/devkit-development/tests/integration/features/proposals/test_proposal_scaffold.py packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/document_reference/tests_
- [ ] [T-04] Use one revision parser and the core ancestry check.
  - **_Boundary**: `packages/devkit-development/src/devkit_adaptive/features/context/repositories/git.py`, `packages/devkit-development/src/devkit_adaptive/features/context/services/staleness.py`, `packages/devkit-development/src/devkit_adaptive/utils/git.py`, `packages/devkit-development/tests/integration/features/context/test_check.py`
  - _Requirements: AC-04_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-development/tests/integration/features/context/test_check.py packages/devkit-development/tests/integration/features/plan packages/devkit-development/tests/integration/features/boundary libs/devkit-core/tests/integration/core/test_git.py_
- [ ] [T-05] Correct gate and file length guidance.
  - **_Boundary**: `packages/devkit-agt/src/devkit_agt/bundles/harness/bundle/instructions/harness-consumption.md`, `packages/devkit-agt/src/devkit_agt/features/rules/services/builtins/file_length/guide.md`
  - _Requirements: AC-05_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check packages/devkit-agt/src/devkit_agt/bundles/harness/bundle/instructions/harness-consumption.md packages/devkit-agt/src/devkit_agt/features/rules/services/builtins/file_length/guide.md_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected --base main_
  - _Exit-Check: uv run --frozen devkit rules check_
