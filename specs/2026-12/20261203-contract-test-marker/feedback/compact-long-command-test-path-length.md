---
id: FB-compact-long-command-test-path-length
title: The compact long-command test fails when the interpreter path is long
scope: repo
kind: friction
category: tool-error
target: packages/devkit/tests/integration/features/compact/test_cli.py
origin: agent
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-03
---

# [FB-compact-long-command-test-path-length] The compact long-command test fails when the interpreter path is long

## 1. Friction / Question (friction, question)

- **Context**: Running `just test-affected` in a Development worktree whose directory name is long
  (`<repo>-wt-dev-<slug>`).
- **Expectation**: `test_a_long_command_is_cut_on_the_run_line_and_kept_in_json` passes wherever the suite runs.
- **Actual**: it fails: the test asserts the shown command matches `.{1,200}` before ` ... +N args`, but the shown
  part starts with the absolute `.venv/bin/python` path, so a long worktree path pushes it past 200 characters.
- **Workaround (or Interpretation Chosen)**: treated as environmental; the compact feature was not changed.
- **Suggestion**: run the command through a short interpreter name (e.g. `python3` resolved by `PATH`) or derive the
  regex bound from the length of the interpreter path.

## Diagnostic Details

- **Reproduction**: `uv run --no-active pytest "packages/devkit/tests/integration/features/compact/test_cli.py::test_a_long_command_is_cut_on_the_run_line_and_kept_in_json"` in such a worktree.
- **Expected / Actual**: pass / `AssertionError` from `re.match` on the `[RUN: ...]` line.
- **Versions**: base a3a372836.
- **Conditions**: worktree path of about 70 characters to `.venv/bin/python`.
- **Workarounds Attempted**: not attempted.
- **Related Assets**: `devkit run` (`devkit_agt.features.compact`).

## Evidence

```text
[RUN: "<worktree>/.venv/bin/python -c 'print(...)' tests/test_000.py ... tests/test_003.py ... +96 args" outcome=passed ...]
assert re.match(r'\[RUN: ".{1,200} \.\.\. \+\d+ args" outcome=passed ', line)  -> None
```

## Resolution

- **Disposition**: Session fix (4578975e3; packages/devkit/tests/integration/features/compact/test_cli.py): the cause was JSON escaping of shlex-added quotes, not path length; the test now checks the decoded command against the 200-character budget, verified for simulated interpreter path lengths 5-199.
