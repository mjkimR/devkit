# Dispatching recurring lifecycle jobs

Create `git-operator` on the first lifecycle job for this Host conversation and repository through
`spec-delegate`'s [host route](../../spec-delegate/references/hosts.md). Reuse its exact agent identity for later
jobs through the host's native continuation (Codex `collaboration.followup_task`, Claude Code Agent resume,
Antigravity's supported continuation). If identity or continuation is unavailable, start a fresh instance from
current observations and repeat current job authority; never infer it from remembered approvals. After Host context
loss rebuild the job from CLI/Git observations and current authority.

The Host keeps user decisions, unit scheduling, worker acceptance, semantic decisions and verification of returned
effects. Planning/Development workers remain one-shot. Before cleanup, quiesce writers and confirm their results;
no two writers may own one worktree. Serialize conflicting jobs within this conversation without promising a
global repository lock.

Before dispatching `execute-integration` (including under `auto`) or `cleanup`, handle optional notes
as Host while task evidence is active. Follow “Before worktree removal” in
`.devkit/managed/development/context/working-context.md`. Keep retirement with the Host.

Each dispatch supplies every field of the `git-operator` role contract's Input, with exact `intended_effects` and
current authority. Repeat them for every job even when the same operator remembers the Unit. A read-only job has no
mutation authority.

For identified work, repeat these steps per job, including retries:

1. After context loss, recover the original references independently of Git state.
2. Stop on missing or conflicting evidence. Before dispatch, verify `devkit spec policy --task-context JSON`.
3. Pass the original `task`, project, request, live work identity and `task_context` continuation per job.

A preparation list is the only multi-job dispatch: a finite, exact list of `prepare-worktree` items with distinct
branches, worktree paths and Units, all naming the same retained base and base ref. Repeat every field per item; the
list's authority covers only its listed items. Send every other operation as one job per dispatch.

Accept only a result with identity and observed refs matching the job, completed_effects and remaining_effects,
checks, blocker_codes and the original cli_result separately from role status. Verify effects with current CLI/Git
observations. Before starting a worker on a `prepare-worktree` or `handoff` result, compare its
`checks.worker_input` (`head`, `dirty_paths`) with your own `git -C <worktree> rev-parse HEAD` and
`status --porcelain`; start it only on a clean HEAD that is `checks.worker_input.head` or a descendant made only of
your own commits since (the post-handoff link fixes); an exit code alone never stands for ready input. `completed` requires every requested effect and check. A zero-exit partial cleanup with remaining
effects is `needs_input` or `failed`, never completed. Inspect unknown/partial state before dispatching a supported,
already-authorized remainder. Return changed scope/refs, dirty resources, active writers, source preparation,
semantic conflicts or denied permission to the Host. Normal integration already includes cleanup; dispatch no
redundant cleanup job.

The operator stops a preparation list at the first item that is not completed and returns later items under
`not_attempted`. Verify each `items` entry as a single-job result against your own CLI/Git observation, or dispatch
`inspect-recovery`, before you act on it. To retry, dispatch a new list naming only the remaining items you still
authorize, with current refs; never repeat a completed item. A retained worktree with a setup or sync remainder is
yours: repair it directly or dispatch a supported operation, because the operator runs no setup `[FIX]`, sync or
registration repair.

Do not emulate an effort level in the dispatch prompt. Projection checks do not prove live execution on every host.
On emulated/unverified routes explicitly report contract/path checks and per-operation permission requests as
substitutes, never as native guarantees.

Direct mode follows existing procedures. If native spawning/continuation or needed permissions are unavailable,
use the documented fresh-instance/direct fallback only where host trust and authority permit; never bypass a refusal.
Operation-specific instructions and raw logs stay with the operator in
[operating procedures](git-operator-operations.md).
