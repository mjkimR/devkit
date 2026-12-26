---
id: TASKS-viewer-sigint-test
spec: SPEC-viewer-sigint-test
plan: PLAN-viewer-sigint-test
---

# [TASKS-viewer-sigint-test] Viewer shutdown test

- [x] **Task 1**: Check the caller's signal disposition and reproduce the shutdown timeout.
  - **_Boundary**: `extensions/devkit-viewer/tests/integration/features/browse/test_cli.py`
  - _Requirements: AC-01_
  - **Verification**: Run the ignored SIGINT command in `SPEC-viewer-sigint-test` and confirm the ten-second timeout.
- [x] **Task 2**: Restore Python's SIGINT handler in the test child before running the CLI.
  - **_Boundary**: `extensions/devkit-viewer/tests/integration/features/browse/test_cli.py`
  - _Requirements: AC-01, AC-02, AC-03_
  - **Verification**: Run the CLI test module with normal and ignored SIGINT and confirm both pass.
