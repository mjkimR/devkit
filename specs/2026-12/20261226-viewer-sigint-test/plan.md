---
id: PLAN-viewer-sigint-test
spec: SPEC-viewer-sigint-test
---

# [PLAN-viewer-sigint-test] Exercise keyboard interruption in the Viewer child

## 1. Constitution & Invariant Review

No conflicts. The foreground process and exit contract in `CAP-VIEW-repository-viewer` and the loopback
server in `ARCH-05-1-containers` remain intact. The test runs the existing CLI in a child interpreter.

## 2. Architecture Overview & Impact

For `SPEC-viewer-sigint-test` AC-01, compare the test runner's SIGINT disposition before and after the test.
Launch the child with the same interpreter and safe path flag. Set Python's interrupt handler there before
running the distribution module as main with `runpy` and `alter_sys=True` to retain module argument handling.
This leaves the runner alone even on a launch failure. Keep the same CLI arguments, pipes, repository
assertions and shutdown waits for AC-02 and AC-03.

The signal setup follows the example in
`packages/devkit-agt/tests/e2e/features/isolated_execution/test_lifecycle.py#OBSERVED_WAIT`.
Keep it separate because that launcher instruments the exec observer and imports its runtime.
The only design change is test process setup. Repository identities, server implementation and operator
procedures do not change, so domain and operations documents need no edits.

## 6. Verification & Test Plan

Run the reproduction in the spec before and after changing the launcher. Confirm the inherited signal
disposition in a Python subprocess and compare the same test in a normal foreground run. Run all of
`extensions/devkit-viewer/tests/integration/features/browse/test_cli.py` under both dispositions.
Run `just lint-check`, `just check`, `just test-affected --base 13dfe4cf1 --tier all`, the sync check and
the committed rules check against 13dfe4cf1.
