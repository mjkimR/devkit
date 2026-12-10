---
id: FB-wave-exit-check-ci-misses-uncommitted-leaf-edits
title: A wave exit check of devkit rules check --ci passes without seeing the leaves' uncommitted edits
scope: repo
kind: friction
category: instruction-conflict
target: spec-tasks skill, Opt-in waves (_Exit-Check)
origin: agent
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-10
---

# [FB-wave-exit-check-ci-misses-uncommitted-leaf-edits] A wave exit check of devkit rules check --ci passes without seeing the leaves' uncommitted edits

## 1. Friction / Question (friction, question)

- **Context**: A one-wave Development graph gave a documentation task `_Exit-Check: uv run devkit rules check --ci`;
  the leaf ran it in the shared checkout before the orchestrator committed the wave.
- **Expectation**: The waves procedure runs a task's declared exits on the combined tree, and leaves never commit,
  so an exit check should judge the uncommitted wave edits.
- **Actual**: `--ci` checks the committed HEAD against the base. It exited `0` and saw only the scaffold's changed
  files, while a working-tree `devkit rules check` reported errors caused by the leaf's edits.
- **Workaround (or Interpretation Chosen)**: The leaf ran the working-tree form; the orchestrator ran the working-tree
  `devkit rules check` on the combined tree before the wave commit.
- **Suggestion**: In the spec-tasks Opt-in waves rules (or the wave procedure, step 5), say that an exit check
  must read the working tree, and name `devkit rules check` (or `--staged` after staging) rather than `--ci` for
  wave exits.

## Diagnostic Details

- **Reproduction**: Uncommitted document edits in a wave leaf, then `uv run devkit rules check --ci` versus
  `uv run devkit rules check` in the same checkout.
- **Expected / Actual**: Expected the edits checked; `--ci` reported the committed range only (3 changed files).
- **Versions**: devkit at the unit's base revision.
- **Conditions**: Orchestrated wave, leaves sharing the activity checkout without commits.
- **Workarounds Attempted**: Working-tree rules check; it found the leaf-caused errors.
- **Related Assets**: `.devkit/managed/spec/skills/spec-tasks/SKILL.md` (Opt-in waves),
  `.devkit/managed/spec/skills/spec-orchestrate/references/waves.md` step 5.

## Evidence

```text
leaf report: "devkit rules check --ci exits 0, but that mode checks the HEAD tree against base (3 changed files),
so it does not see my uncommitted edits"; a working-tree run of devkit rules check reported errors.
```

## Disposition

- **Disposition**: The spec-tasks Opt-in waves rules and step 5 of the spec-orchestrate wave procedure now direct
  `_Exit-Check:` and wave rules checks to the working tree (`devkit rules check`, or `--staged` after staging),
  never `devkit rules check --ci`. Changed `skills/spec-tasks/SKILL.md` and
  `skills/spec-orchestrate/references/waves.md` in the spec bundle source; the spec bundle guidance tests and
  `devkit sync --check` pass.
