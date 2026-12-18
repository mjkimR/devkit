---
id: TASKS-adaptive-task-entry
spec: SPEC-adaptive-task-entry
plan: PLAN-adaptive-task-entry
---

# Task Breakdown for `SPEC-adaptive-task-entry`

## Implementation

- [x] **Task 1**: Carry the task choice through the adaptive bundle and exercise installed and projected behavior
  - **_Boundary**: `packages/devkit-adaptive/`, `guides/INSTALL_GUIDE.md`, `docs/capabilities/delivery/CAP-DLV-adaptive-development.md`, `docs/usecases/delivery/UC-advance-an-idea.md`
  - _Requirements: AC-01, AC-02, AC-03, AC-04_
  - **Verification**: `uv run pytest packages/devkit-adaptive/tests` and the continuity replay in the plan

## Verification evidence

At the implementation tree of Task 1, the isolated wheel suite executed the projected JSON examples
and checked the next ordinary request, policy changes and errors, original and legacy evidence,
finished and unknown state, conflicting origins and repeated selectors. Each resolver call compared
file bytes, refs, status and index. The full package run passed 551 tests.

A separate local pytest fixture ran devkit in fresh processes with both bundles. Its Git revisions
below identify temporary fixture states, separate from the development branch.

- **Observed**. Ordinary feature intake returned sdd/default. The explicit build-7 task returned
  adaptive-dev with origin /adaptive-dev. The fixture created one bound feature spec and confirmed
  dev-integration policy ask. The entire specs tree stayed byte-identical through adaptive work.
  After changing policy, completing that bound spec without reconciliation failed RULE-spec-lifecycle.
  A malformed capability failed RULE-id-convention.
- **Observed**. Starting at e329e2e, the experiment assignment passed boundary audit and task planning.
  After trial f00a7a7 and pause 4d32444, changing policy at 0a9d8a3 made context check report stale=yes.
  Git showed the same checkout and clean status. Continuation preserved both tasks. The batch plan ran.
  After c3cd675 a target-only arithmetic regression at 3084160 failed the workload. The failure checkpoint
  retained build-7. Its repair assignment passed audit, task planning and batch planning. The repaired
  source f0173c5 passed fresh execution. Finished state rejected continuation.
- **Comparable fixture**. Five alternating pairs on one machine ran 35 assertions over the same seven
  signed inputs, including zero and both branches. The same Python workload recomputed a deterministic
  PBKDF2 test fixture per case or shared it once per run. Timings include fixture setup and exclude process
  startup. Before target drift the median fell from 56.55 to 1.65 ms. On the repaired source the median
  fell from 57.85 (55.97–59.60) to 1.68 ms (1.65–1.77). Both modes exercised all seven inputs and
  checked their expected outputs. Only this example met the halving target. No repository speedup is claimed.
- **Simulated Host actions**. The fixture modelled the role briefs, pause, sequence handoff, review,
  authorized landing and refusal decisions. The direct fixture commit represents landing. It ran no
  real approval, merge or independent product trial. For wrong project, wrong worktree, a foreign assignment
  and competing context ownership the Host withheld writes. Read-only context and boundary commands
  preserved the foreign boundary, sampled files, index and refs. These checks cannot enforce correct
  attribution or coordination by a future agent.
