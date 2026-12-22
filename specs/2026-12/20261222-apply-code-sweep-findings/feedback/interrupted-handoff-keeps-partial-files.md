---
id: FB-interrupted-handoff-keeps-partial-files
title: An interrupted proposal handoff keeps partial files
scope: repo
kind: change-request
category: rollback
target: packages/devkit-spec/src/devkit_spec/features/proposals/usecases/handoff.py
origin: agent
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-22
---

# [FB-interrupted-handoff-keeps-partial-files] An interrupted proposal handoff keeps partial files

## 1. Friction

- **Context**. Finding 16 of `MAT-graph-cli-code-sweep` fixed the rollback of an interrupted `devkit spec new`.
- **Expectation**. An interrupted `devkit spec proposal handoff` restores the edited files and removes the written ones.
- **Actual**. The write block of the handoff rolls back only on `Exception`. A `KeyboardInterrupt` leaves the written spec
  bundle, moved materials and edited decision pointers. This follows from reading the code and was not reproduced.
- **Workaround**. Discard the uncommitted changes in the handoff worktree and run the handoff again.
- **Suggestion**. Roll back on `BaseException` and re-raise the interrupt, as `create_spec` does. Test an interrupt during a
  write and during a move.

## Evidence

`handoff.py:532` catches `Exception` around `_restore` and `roll_back`.

## Disposition

Resolved by `SPEC-close-sweep-follow-ups`. The handoff rolls back on an interrupt and re-raises it. A test interrupts it after an
ADR edit, before a rename and after a rename, compares every file and reruns the handoff.
