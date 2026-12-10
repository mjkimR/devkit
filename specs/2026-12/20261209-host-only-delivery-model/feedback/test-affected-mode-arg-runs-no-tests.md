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
status: resolved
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

## Disposition

- **Disposition**: dev-repo-hygiene-fixes (`scripts/affected_tests.py`, `AGENTS.md`, `docs/development/ci-cd.md`,
  `packages/devkit/tests/e2e/package/test_affected_tests.py`): `just test-affected` refuses a bare `key=value`
  argument with `TEST_ARGUMENT_UNKNOWN`, naming the automatic `mode=full` fallback, and the guidance now says "do not
  suppress its automatic `mode=full` fallback" with no literal argument; verified by
  `test_the_command_refuses_a_bare_setting_and_names_the_automatic_fallback`, `test_a_bare_setting_is_refused` and
  `test_an_option_value_with_an_equals_sign_passes`.
