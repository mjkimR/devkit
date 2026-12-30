---
id: FB-dispatch-401-temp-path
title: Dispatch test mistakes a temporary path for leaked error text
scope: repo
kind: friction
category: other
target: extensions/devkit-dispatch/tests/integration/features/codex/test_run.py
origin: agent
severity: workaround
recurring: false
status: open
created_at: 2026-12-30
---

# [FB-dispatch-401-temp-path] Dispatch test mistakes a temporary path for leaked error text

## 1. Friction / Question

The Dispatch integration test produced a false positive on a temporary directory name.

- **Context**. The full test selection ran the completed-turn scenario with a failed inner command.
- **Expectation**. The response excludes the inner command's error and retains the workspace path.
- **Actual**. The error arrays were empty and the final message matched. A substring assertion found
  `401` in the fixture path inside the serialized response.
- **Workaround**. Rerunning the entire test module with a fresh fixture path cleared the failure.
- **Suggestion**. Check the leaked error text in the relevant response fields. Include a workspace path
  containing `401` to prove it remains valid while leaked error details still fail the test.

## Diagnostic Details

- **Reproduction**. Run `just test-affected --base main --tier all -- -n 4 -rs` with a pytest directory named `pytest-401`.
- **Expected / Actual**. The scenario should pass. Its final assertion rejected a legitimate path.
- **Versions**. Revision `a2f4b09facd7994c4b89edb7b18dd18abaf87cd1`, Python 3.12.8, pytest 9.1.1.
- **Conditions**. Linux, four xdist workers, full fallback.
- **Workarounds Attempted**. Reran the unchanged module with four workers. All 38 tests passed.
- **Related Assets**. `test_a_failed_command_inside_a_completed_turn_is_not_a_run_failure` at line 339.

## Evidence

```text
assert "401" not in result.stdout
'401' is contained in <temp>/pytest-401/popen-gw0/test_a_failed_command_inside_a0
Full run 11862 passed, 24 skipped, 1 failed
Unchanged test_run.py rerun 38 passed
```
