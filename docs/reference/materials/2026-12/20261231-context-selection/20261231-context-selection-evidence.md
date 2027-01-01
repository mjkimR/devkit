---
id: MAT-context-selection-evidence
title: What remains available after losing the assignment
created_at: 2026-12-31
---

# [MAT-context-selection-evidence] What remains available after losing the assignment

## Starting conditions

At `df0bf8db70cba0490b11785ee9968c43d534cd7c`, the Scout and worker checked
`packages/devkit-dist/src/devkit_dist/features/project/`. In `cli.py` bare refresh skips stdin.
In `usecases/working_context.py:217-230` it then refuses before lookup.
`repositories/working_context.py:30-49,72-99` gets Git's common directory and root without inherited
Git overrides but addresses a note by project, task ID and assignment.
`packages/devkit-dist/tests/e2e/cli/test_working_context.py:72-97` constructs confirmation in advance.
That control cannot test a caller that forgot the task. See `FB-confirmed-context-input-burden` and
`MAT-proposal-outcome-scenario` for the nine fields and their sources.

The Host reported the following observations. Planning did not repeat them.

- Real Codex CLI 0.180.0 with an isolated loopback model exposed distinct shell `CODEX_THREAD_ID`
  values for the Host and two native children. They survived manual compaction. Child IDs matched
  spawn results. The Host also reported startup and resume checks and a child that kept its ID
  through automatic compaction. A session ID need not distinguish these callers.
- On the reported foundation run at `5d257de90`, all three bound callers got
  `CONTEXT_UNVERIFIED` before and after compaction. Controls with confirmation read their own notes.
  A separate live shell stub kept its ID. Neither observation demonstrates the proposed read.
- The user's Claude Code 2.1.358 observation found a shared session ID. It cannot separate callers.

The reused-thread example in `MAT-agent-working-context-evidence` still applies. A CLI cannot
distinguish a silently inherited identical environment from its owner. Support assumes a host that
actually supplies a distinct thread per actor, truthful binding and withdrawal before reassignment.
It cannot prove job continuity, native authentication, or automatic compaction coverage for all roles.

## Planning worker comparison

| Choice | First useful read | Repeated cost and reversal |
| --- | --- | --- |
| Minimal change, fill Git and caller fields for confirmation | Still needs continuation, request, assignment, role, scope and confirmation first. | Local change but repeats the reconstruction in `FB-confirmed-context-input-burden`. |
| Native read from existing bindings | Git and thread identify the caller's live notes, even with no remembered task. | Reads inspect local bindings. Keep one source of changes. Disabling discovery leaves explicit recovery. |
| Separate thread index or launcher | Can locate a record if its mapping is current. | Duplicates binding lifetime across bind, replace and retire or adds setup to every shell. A stale pointer still needs checking. |

Select the second option. Recovering without reconstructing any field is the deciding requirement.
The extra local lookup is preferable to maintaining another mapping. Measure against the same bound
Host and two children with hooks off. Count caller-supplied recovery inputs, missed corrections,
missed pending actions, disclosures and wrong resumptions. Record cost including setup and retirement.
The reported baseline establishes refusal only. The Host owns any matched before/after measurement.
