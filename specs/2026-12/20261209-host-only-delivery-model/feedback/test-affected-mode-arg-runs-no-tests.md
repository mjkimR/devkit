---
id: FB-test-affected-mode-arg-runs-no-tests
title: just test-affected mode=full runs no tests instead of forcing the full selection
scope: repo
kind: friction
category: tool-error
target: scripts/affected_tests.py (just test-affected)
origin: agent
severity: workaround
recurring: false
status: open
created_at: 2026-12-09
---

# [FB-test-affected-mode-arg-runs-no-tests] just test-affected mode=full runs no tests instead of forcing the full selection

## 1. Friction / Question (friction, question)

- **Context**: A Development worker ran the final verification tier; the payload and `AGENTS.md` say to run
  `just test-affected` and "keep its `mode=full` fallback", and a prior worker record wrote the check as
  `test_affected: ... mode=full`.
- **Expectation**: Either `mode=full` is an accepted argument that forces the full selection, or the recipe refuses an
  argument it does not understand.
- **Actual**: `just test-affected mode=full` forwarded `mode=full` to pytest as a path; the selector printed
  `[TEST_SELECTION: mode=full ...]` but pytest collected `0 items` and exited 5 ("no tests ran"), and the recipe failed.
- **Workaround (or Interpretation Chosen)**: Ran `just test-affected` with no argument; it fell back to the full
  selection on its own (7861 passed).
- **Suggestion**: Make `affected_tests.py` reject a bare `key=value` argument before `--` with a fix naming
  `just test-affected` (the fallback is automatic), or word the `AGENTS.md` verification line as "do not suppress its
  automatic full-suite fallback".

## Evidence

```text
[TEST_SELECTION: mode=full base=main changed=204 paths=447 reason=packages/devkit-dist/src/devkit_dist/features/project/models/receipt.py]
[RUN: "... pytest -n auto ... +447 args" outcome=failed exit=5]
8 workers [0 items]
no tests ran in 22.76s
```
