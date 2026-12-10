---
id: FB-leaf-pytest-basetemp-in-scratch-finds-worktree-root
title: A leaf's pytest basetemp under its in-worktree scratch makes workspace-root fixtures find the worktree
scope: repo
kind: friction
category: instruction-conflict
target: packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-orchestrate/SKILL.md.jinja
origin: agent
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-08
---

# [FB-leaf-pytest-basetemp-in-scratch-finds-worktree-root] A leaf's pytest basetemp under its in-worktree scratch makes workspace-root fixtures find the worktree

## 1. Friction / Question (friction, question)

- **Context**: A wave leaf ran its permitted pytest exit with `--basetemp` set inside its private scratch directory
  under the activity worktree (`<worktree>/scratch/<task ID>/`), as the brief directed for per-leaf scratch.
- **Expectation**: Per-leaf scratch keeps leaf outputs apart without changing test results.
- **Actual**: `test_wave_check.py` builds a `.devkit/` project in `tmp_path` and resolves the workspace root from
  there; with `tmp_path` inside the worktree, root discovery found the worktree and 16 tests failed with
  `SPEC_WAVE_UNIT_UNREADABLE`, unchanged tests included. With a basetemp outside the repository all 98 passed.
- **Workaround (or Interpretation Chosen)**: The leaf and the orchestrator reran with a basetemp outside the
  worktree (session scratchpad or system temporary directory).
- **Suggestion**: Where the wave procedure and the `implementer` brief name the `<probe path>/<task ID>/` scratch,
  state that pytest-managed temporary directories (`--basetemp`) stay in an isolated system temporary directory, as
  the development-worker contract already allows, so fixtures that discover a project root are not captured by the
  worktree.

## Diagnostic Details

- **Reproduction**: `uv run --frozen pytest packages/devkit-spec/tests/integration/features/worker/test_wave_check.py
  --basetemp=<worktree>/scratch/T-01/pt -p no:cacheprovider` in a devkit worktree.
- **Expected / Actual**: all pass / 16 failed with `SPEC_WAVE_UNIT_UNREADABLE`.
- **Versions**: devkit at `SPEC-wave-verification-tiers` development head.
- **Conditions**: basetemp below a directory tree that contains `.devkit/`.
- **Workarounds Attempted**: basetemp outside the repository; passed.
- **Related Assets**: `FB-consumer-probe-in-worktree-joins-uv-workspace` (resolved; a different tool captured by the
  same in-worktree placement), the per-leaf scratch introduced by `SPEC-wave-verification-tiers`.

## Evidence

```text
T-01 leaf report: with --basetemp=<worktree>/scratch/T-01/pt, 16 failed / 82 passed, all in test_wave_check.py;
with --basetemp outside the repository, 98 passed.
```

- **Disposition**: dev-spec-guidance-hygiene (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-orchestrate/references/waves.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/roles/implementer.md`): the wave dispatch step and the implementer role direct pytest's `--basetemp` to the system temporary directory, never under the in-worktree scratch, so root-discovering fixtures do not find the worktree; verified by review of the diff.
