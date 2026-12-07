---
id: FB-envelope-commit-literal-pathspecs-break-sync-check
title: devkit workflow envelope commit fails because its literal pathspecs break the sync check hook
scope: repo
kind: friction
category: tool-error
target: devkit workflow envelope commit
origin: agent
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-07
---

# [FB-envelope-commit-literal-pathspecs-break-sync-check] devkit workflow envelope commit fails because its literal pathspecs break the sync check hook

## 1. Friction / Question (friction, question)

- **Context**: Development worker committing the sole pending `feedback-01.yaml` at `collect-feedback` with the
  explicit single-envelope commit.
- **Expectation**: `devkit workflow envelope commit --unit <dir> --file envelopes/feedback-01.yaml` stages the file
  and commits it through the ordinary hooks.
- **Actual**: the commit fails with `ENVELOPE_COMMIT_FAILED`; the pre-commit verify gate runs
  `uv run devkit sync --check`, which inherits `--literal-pathspecs` and fails with `GIT_FAILED` from
  `git check-ignore` ("pathspec magic not supported by this command: 'literal'"), so the gate reports
  `GATE_VERIFY_NOT_RUN`. The file is left staged.
- **Workaround (or Interpretation Chosen)**: committed the envelope with a plain `git commit`.
- **Suggestion**: do not export `GIT_LITERAL_PATHSPECS` to hook subprocesses, or have `sync --check` clear it before
  calling `git check-ignore`.

## Diagnostic Details

- **Reproduction**: in a worktree whose only pending file is a new envelope, run
  `uv run devkit workflow envelope commit --unit <dir> --file envelopes/<kind>-NN.yaml`.
- **Expected / Actual**: expected one commit / observed `ENVELOPE_COMMIT_FAILED` with `GATE_VERIFY_NOT_RUN`.
- **Versions**: branch `dev-opt-in-contract-evidence` at `5bf7ea102`.
- **Conditions**: macOS, the repository's pre-commit verify gate running `uv run devkit sync --check`.
- **Workarounds Attempted**: plain `git commit` of the same file succeeded.
- **Related Assets**: `devkit workflow envelope commit`, `devkit sync --check`, the commit gate's verify commands.

## Evidence

```text
[ERROR]  (ENVELOPE_COMMIT_FAILED) git --literal-pathspecs failed ...: [ERROR]  (GATE_VERIFY_NOT_RUN) verification could not run: uv run devkit sync --check
  > [ERROR]  (GIT_FAILED) git check-ignore failed ...: fatal: .devkit/config.local.toml: pathspec magic not supported by this command: 'literal'
```

- **Disposition**: session dev-feedback-hygiene-fixes (`packages/devkit/src/devkit_agt/features/workflow/repositories/envelope_commit.py`): the commit call no longer passes `--literal-pathspecs`, so hooks no longer inherit `GIT_LITERAL_PATHSPECS=1`; verified by `test_hooks_run_without_literal_pathspec_magic` (a pre-commit hook running `git check-ignore`), red before and green after.
