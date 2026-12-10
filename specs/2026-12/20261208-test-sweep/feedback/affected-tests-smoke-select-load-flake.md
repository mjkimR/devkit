---
id: FB-affected-tests-smoke-select-load-flake
title: An affected-tests selection test failed once under concurrent load
scope: repo
kind: question
category: other
target: packages/devkit/tests/e2e/package/test_affected_tests.py
origin: agent
severity: noise
recurring: false
status: dismissed
created_at: 2026-12-09
---

# [FB-affected-tests-smoke-select-load-flake] An affected-tests selection test failed once under concurrent load

## 1. Friction / Question (friction, question)

Nature: a possible load-dependent flake outside the test-sweep findings.

- **Context**: During `SPEC-test-sweep` wave 1, a leaf ran the affected-tests selector tests while other leaves ran
  suites and edited files in the same checkout.
- **Expectation**: `test_files_no_test_reads_select_nothing[tests/e2e/smoke_integration.py]` is deterministic.
- **Actual**: It failed once under that load. The run left no traceback in the committed records, and the sweep's F1.1
  equivalence check on the quiet tree (the memoized ROOT workspace against a fresh scan) matched.
- **Workaround (or Interpretation Chosen)**: Left unchanged; it is outside the unit's findings, and the failure may come
  from sibling leaves editing the scanned tree during the run rather than from the test itself.
- **Suggestion**: Rerun the node in a loop on a quiet tree. If it fails there, check whether the selection reads files
  another process can change mid-scan; otherwise close this as concurrent-edit noise.

## Diagnostic Details

- **Reproduction**: unknown; seen once under concurrent leaf load and edits.
- **Expected / Actual**: pass expected; one failure without a captured traceback.
- **Versions**: worktree of SPEC-test-sweep during wave 1.
- **Conditions**: macOS, several pytest sessions and editing leaves in one checkout.
- **Workarounds Attempted**: none.
- **Related Assets**: `packages/devkit/tests/e2e/package/test_affected_tests.py`, `scripts/affected_tests.py`.

## Evidence

```text
worker-01 report: "Load-flake candidates ... test_affected_tests.py::test_files_no_test_reads_select_nothing[tests/e2e/smoke_integration.py]"
```

- **Disposition**: dismissed: not reproduced (5/5 passes on a quiet tree). Fresh evidence: a captured traceback on a quiet tree.
