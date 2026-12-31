---
id: MAT-agent-working-context-evidence
title: What a returning shell can establish
created_at: 2026-12-31
---

# [MAT-agent-working-context-evidence] What a returning shell can establish

Source snapshot `19ce0c5278a6501828c8d3a19c14ebdb352851a6`. The two independent Scouts read the
clean working tree. Pre- and post-run snapshots matched, including the real index and HEAD.
The role boundaries were emulated through scoped reads and comparisons.

## Identity evidence

The reported local probes in the original draft did not test compaction. They were not repeated here.
In the tagged Codex source, [thread and session accessors](https://github.com/openai/codex/blob/rust-v0.180.0/codex-rs/core/src/session/session.rs#L732-L740)
distinguish a concrete caller from its shared session.
[Session initialization](https://github.com/openai/codex/blob/rust-v0.180.0/codex-rs/core/src/session/session.rs#L1095-L1111)
can reuse a resumed or inherited identity. These links use literal tagged file lines checked with `nl -ba`.
The second Scout’s shell links use rendered offsets. The links here correct those offsets. The
[shell environment](https://github.com/openai/codex/blob/rust-v0.180.0/codex-rs/protocol/src/shell_environment.rs#L172-L175)
sets the thread variable conditionally, and [session injection](https://github.com/openai/codex/blob/rust-v0.180.0/codex-rs/core/src/exec_env.rs#L37-L42)
is separate. Claude Code documents a [shell session ID](https://code.claude.com/docs/en/env-vars) and
[a child identifier in hook events](https://code.claude.com/docs/en/hooks#common-input-fields).
[PostCompact](https://code.claude.com/docs/en/hooks#postcompact) describes events. It does not establish
a distinct shell caller when hooks are off. The Claude pages are unversioned.

### Synthetic counterexample

An in-memory tuple comparison used the same repository, worktree and caller for three cases. For compaction
the current assignment generation remained g1. For reuse and handoff it changed to g2. The stored generation
was g1. These are controlled inputs, not observed host behavior.

| Case | Repository, tree and caller match | Also require current generation | No independent generation |
| --- | --- | --- | --- |
| Same assignment after loss | yes | release | withhold |
| Reused caller or handoff | yes | withhold | withhold |
| Different child or missing identity | no | withhold | withhold |

If the host replays g1 on a reused thread, the observations are indistinguishable. Such a transport
cannot qualify for implicit refresh. Test that exact case with the actual host before enabling it.
Without an independent assignment channel use a confirmed handoff. No live host permission, timing,
compaction or improvement claim follows from the simulation.

### Lost receipt

A second in-memory check used a single record keyed by project, tree, task, request, Host slot, role
and scope. With those facts supplied independently, the same thread could recover the view without
the generation. A different task or missing evidence withheld it. A new thread got nothing before
stop confirmation, then only the observed version (g1, 3) for replacement. That version matched
until an intervening update to (g1, 4). All seven predicate checks passed. They assume a truthful
independent confirmation. They do not establish how a native host supplies it.

## Storage and cost comparison by Planning

| Option | Evidence and immediate cost | Recurring cost and reversal |
| --- | --- | --- |
| Existing handoff only | No new storage. The SDD continuation still requires original evidence. | Reconstruct unrecorded decisions or repeat the investigation. Keep this route available even after rollout. |
| Minimal change, checkout-local notes | `packages/devkit-dist/src/devkit_dist/features/distribution/services/installation/workspace.py:30-46` sets the transient root per checkout. One local writer is simple. | A Host and linked worker would need a second copy or explicit transfer on worktree changes. Disposable copies are removable, but either can go stale. |
| Selected structure, common Git directory | `packages/devkit-development/src/devkit_adaptive/features/boundary/repositories/records.py:25-30` shows the shared location. Pay for separate permissions and a version check at each write. | One current copy per assignment avoids repeated transfers. If access fails, use the brief. Retire notes without changing project state. |
| Extend existing Adaptive records | Boundary snapshots own scope. `CAP-DLV-adaptive-development#current-context-record` owns project handoff, and `CAP-DLV-adaptive-development#host-scratchpad` excludes command reads. | Coupling progress to any one of these would conflate lifetime or authority, and SDD would still need a second mechanism. |

Use the common location for linked checkouts because a duplicate fact can revive a superseded next step.
This weighs stability above speed per `global/intent/orchestration-purpose`. Sharing a location does
not grant sandbox access. Neither a sandbox write nor paid host sessions were exercised.

## Candidate implementation primitives

Use `packages/devkit-dist/src/devkit_dist/features/project/usecases/task_approach.py#ResolveTaskApproach`
for the shape and agreement of original evidence. The Host still verifies the actual work.
Use `libs/devkit-core/src/devkit_core/core/git.py#run_git_text` for the common-directory query,
`libs/devkit-core/src/devkit_core/core/locks.py#file_lock` for a bounded same-assignment writer lock and
`libs/devkit-core/src/devkit_core/core/files.py#atomic_write_text` with private mode for a complete replacement.
Create a private parent before writing. Never create a lock on a read-only refresh.
A synthetic revision check wrote a and b from (g1, 0) to (g1, 1), refused another a update from (g1, 0),
rebound a to (g2, 0), then refused the delayed g1 update. Final b remained (g1, 1). This serial trace
tests the comparison predicate only. Actual races, lock behavior and interrupted writes need integration tests.
