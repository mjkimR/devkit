---
id: FB-isolated-cleanup-retry-load-flake
title: The isolated execution interrupted-cleanup test failed once under concurrent load
scope: repo
kind: question
category: other
target: packages/devkit/tests/e2e/features/isolated_execution/test_lifecycle.py
origin: agent
severity: noise
recurring: false
status: dismissed
created_at: 2026-12-08
---

# [FB-isolated-cleanup-retry-load-flake] The isolated execution interrupted-cleanup test failed once under concurrent load

## 1. Friction / Question (friction, question)

Nature: a possible load-dependent flake outside the test-sweep findings.

- **Context**: A test-sweep leaf ran `isolated_execution/test_lifecycle.py` while other leaves ran suites in the same
  checkout.
- **Expectation**: The lifecycle tests are deterministic under load after the sweep replaced their fixed sleeps with
  polls (F1.2, F1.5, F1.6).
- **Actual**: `test_interrupted_cleanup_status_and_safe_explicit_retry[False]`, which no finding named, failed once
  with no traceback captured. On the quiet final tree the whole file passed 20 of 20 runs while three other loop groups
  ran concurrently.
- **Workaround (or Interpretation Chosen)**: Left unchanged; it is outside the unit's findings and the guards forbid
  retries or longer timeouts.
- **Suggestion**: Confirm whether this test waits on wall-clock time or a fixed sleep; if so, give it the same poll
  helper the sweep added to the file.

## Diagnostic Details

- **Reproduction**: unknown; seen once under concurrent leaf load.
- **Expected / Actual**: pass expected; one failure without a captured traceback.
- **Versions**: worktree of SPEC-test-sweep on base 144d24b6a.
- **Conditions**: macOS, several pytest sessions running at once in one checkout.
- **Workarounds Attempted**: none; a 20-run loop of the file on the final tree passed 20 of 20.
- **Related Assets**: `packages/devkit/tests/e2e/features/isolated_execution/test_lifecycle.py`.

## Evidence

```text
leaf return: "observed load flake outside scope: test_interrupted_cleanup_status_and_safe_explicit_retry[False] failed once under concurrent load (no traceback)"
final tree loop: isolated_execution/test_lifecycle.py ok=20 fail=0
```

- **Disposition**: dismissed: not reproduced (20/20 and 5/5 passes). Fresh evidence: a captured traceback on a quiet tree.
