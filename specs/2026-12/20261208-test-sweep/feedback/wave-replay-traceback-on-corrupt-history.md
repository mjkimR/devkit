---
id: FB-wave-replay-traceback-on-corrupt-history
title: The wave recovery replay script crashes with a traceback instead of printing Hold on two corruption cases
scope: repo
kind: friction
category: tool-error
target: packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-orchestrate/references/recovery.md
origin: agent
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-08
---

# [FB-wave-replay-traceback-on-corrupt-history] The wave recovery replay script crashes with a traceback instead of printing Hold on two corruption cases

## 1. Friction / Question (friction, question)

- **Context**: Strengthening the corrupted-history recovery test (F4b.9 of the test-sweep unit) to assert one exact
  outcome per corruption case.
- **Expectation**: "Resume a wave" step 2 says the replay prints each entry and, "On any failed Git command, unreadable
  snapshot, invalid entry or failed comparison, hold dispatch". The script's own exits print `Hold: <reason>`.
- **Actual**: Only the rewritten-entry case exits with `Hold: journal changed at <commit>`. A repeated entry heading
  in a historical snapshot raises an uncaught `WaveGraphInvalidError`, and a commit that deleted and later restored
  the task file raises an uncaught `subprocess.CalledProcessError` from `git show`. Both end in a Python traceback
  with exit 1 and no `Hold:` line.
- **Workaround (or Interpretation Chosen)**: The test pins each case's current failure (exit 1, empty stdout, first
  and last stderr line); a traceback still stops dispatch, which matches "hold" in effect.
- **Suggestion**: Wrap the snapshot read and parse in the script so both cases print `Hold: <reason> at <commit>`,
  then tighten the test to the `Hold:` line for all three cases.

## Diagnostic Details

- **Reproduction**: `uv run --frozen pytest -q packages/devkit-spec/tests/integration/features/worker/test_wave_recovery.py -k broken_historical`
  with the assertion changed to expect a `Hold:` line in the `repeated` and `delete_and_recreate` cases.
- **Expected / Actual**: expected `Hold: ...` on stderr; actual a traceback ending in the two exceptions above.
- **Versions**: worktree of SPEC-test-sweep on base 144d24b6a.
- **Conditions**: any repository whose first-parent `tasks.md` history holds such a commit.
- **Workarounds Attempted**: pinning the current failure in the test; no product change.
- **Related Assets**: `spec-orchestrate` skill `references/recovery.md` (step 2 script),
  `packages/devkit-spec/tests/integration/features/worker/test_wave_recovery.py`.

## Evidence

```text
repeated: Traceback (most recent call last): ... devkit_spec.base.errors.WaveGraphInvalidError: line N: undeclared wave or non-increasing attempt: ### Wave 1 / attempt 1 — green
delete_and_recreate: fatal: path '<tasks.md>' exists on disk, but not in '<commit>' ... subprocess.CalledProcessError: Command '['git', 'show', '<commit>:<tasks.md>']' returned non-zero exit status 128.
rewrite: Hold: journal changed at <commit>
```

- **Disposition**: dev-spec-guidance-hygiene (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-orchestrate/references/recovery.md`, `packages/devkit-spec/tests/integration/features/worker/test_wave_recovery.py`): the replay script wraps the snapshot read and parse, so an unreadable snapshot prints `Hold: unreadable snapshot at <commit>` and an invalid entry prints `Hold: invalid entry (<reason>) at <commit>`, exiting like the other Hold paths; verified by `test_broken_historical_evidence_holds_even_after_restoration`, which now asserts the Hold line and no traceback for all three cases.
