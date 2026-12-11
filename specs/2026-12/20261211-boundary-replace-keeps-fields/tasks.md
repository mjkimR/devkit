---
id: TASKS-boundary-replace-keeps-fields
spec: SPEC-boundary-replace-keeps-fields
plan: PLAN-boundary-replace-keeps-fields
---

# [TASKS-boundary-replace-keeps-fields] Boundary replace keeps unrestated fields

- [ ] **Task 1**: Regression test reproducing the dropped fields on `snapshot --replace`
  - **_Boundary**: `packages/devkit-adaptive/tests/integration/features/boundary/test_snapshot.py`
  - _Requirements: AC-01_
  - **Verification**: `uv run pytest packages/devkit-adaptive/tests/integration/features/boundary/test_snapshot.py`
- [ ] **Task 2**: Keep unrestated fields on replace, `--no-commit`, optional `--scope`, unparseable-record warning, with
  tests
  - **_Boundary**: `packages/devkit-adaptive/src/devkit_adaptive/features/boundary/usecases/snapshot.py`,
    `packages/devkit-adaptive/src/devkit_adaptive/features/boundary/cli/commands.py`,
    `packages/devkit-adaptive/tests/integration/features/boundary/test_snapshot.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05_
  - **Verification**: `uv run pytest packages/devkit-adaptive/tests/integration/features/boundary`
- [ ] **Task 3**: Host guidance re-snapshots with `--replace` alone, with its pinning test
  - **_Boundary**: `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/skills/adaptive-dev/references/delegation.md`,
    `packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev_kernel.py`
  - _Requirements: AC-06_
  - **Verification**: `uv run pytest packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev_kernel.py`
