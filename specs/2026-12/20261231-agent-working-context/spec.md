---
id: SPEC-agent-working-context
title: Recover each agent’s task notes after compaction
summary: Let each agent recover its own decisions, evidence and next action without remembering a task ID.
status: in-progress
created: 2026-12-31
related_capabilities: [CAP-DIST-sync-and-transactions, CAP-HARN-agent-guidance, CAP-DLV-adaptive-development]
related_usecases: [UC-route-development-intent]
workflow: sdd-spec-feature
---

# [SPEC-agent-working-context] Recover each agent’s task notes after compaction

## 1. Problem Statement & Motivation

**Purpose.** After compaction, the Host and each delegated agent can recover their own task notes without
remembering a task ID. Recovery should prevent an agent from resuming another assignment or
repeating work the user corrected. After a forced quit, surviving notes can help a Host reconstruct
unfinished work even if recent progress was never recorded.

### 1. Background & Hypothesis

A Host can lose the reason a user ruled out an action while a delegate still has the old next step.
Git can show the edit. It cannot show that conversation-only correction. Keep the latest instruction
and the unfinished decision available to whoever must act, even if recovery takes an extra exchange
(`global/intent/orchestration-purpose`, Priority).

A reported Codex probe saw separate thread IDs and a shared session. A reported Claude Code 2.1.358
probe saw a shared session ID. Neither exercised compaction. `MAT-agent-working-context-evidence`
distinguishes shell identity from assignment continuity. A command can help an agent remember its work.
It cannot tell whether a reused thread still has the same job from the thread ID alone.

## 2. User Stories

In `UC-route-development-intent` a returning agent can continue an identified task.

- **US-1** As Host, I can check my latest instruction and outstanding work before acting on a late report.
- **US-2** As a delegate, I can recover my confirmed assignment without seeing a sibling's private progress.
- **US-3** As a replacement, I can reconstruct an interrupted action even after losing a receipt or changing checkout.

## 3. Non-Goals

**Scope Excluded.** No multiple named contexts or tags, propagation of corrections across assignments, hook reminders,
automatic checkpointing, tracking service, transcript archive, continual synchronization, heartbeat,
crash detection, automatic takeover or replay. No guarantee about unsaved work or exactly-once effects.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Keep the original task and authority

- Given an active task under either default,
- When an agent skips notes or reloads guidance,
- Then the same task and origin continue with zero new workflow records or approvals.

Under either default, exercise SDD Unit and session work and Adaptive with and without a workspace.
Opt out, load guidance twice, delete disposable notes and change the default. Check identical task and
origin, no new Unit, allocation, gate or permission, and unchanged required reads and verification.
A changed or missing original reference holds continuation. Preserve the option to repeat investigation.
Read `ADR-task-approach` §4, `CAP-DIST-sync-and-transactions#unresolved-continuation`,
`ADR-adaptive-kernel-recast` §4 and `global/intent/adaptive-delegation`, Priority.

### [AC-02] Recover the right next step

- Given a corrected Host instruction and two scoped assignments,
- When each confirmed caller refreshes after context loss,
- Then each gets one current view (exit 0) and no other assignment.

With a Host, linked-worktree writer and concurrent read-only reviewer, lose context after saving
a conversation-only correction to the caller's own next step. With no evaluator hint, each actor
discovers refresh or requests its brief before acting. On a verified route omit all arguments and
forget the name. Check only the caller's brief, current correction, verification step and open decisions
appear. The Host sees outstanding assignments and holds a late conflicting report. The reviewer
cannot write. Record manual and automatic compaction separately, including actual host, version,
first action and disclosure. Read `global/intent/orchestration-purpose`, Priority and the user’s
manual recovery decision in §5. Extra verification time is accepted.

### [AC-03] Refuse an ambiguous read

- Given no proven assignment channel,
- When a caller runs bare refresh,
- Then exit 2 with `CONTEXT_UNVERIFIED` and no private fields.

Vary missing and inherited caller or receipt, shared session, reused thread, conflicting task,
concurrent repositories with identical names, closed assignment, denied storage and corrupt record.
Assert no private output, binding change or silent fallback to another note. Confirm or reissue one
assignment explicitly and check the next authorized action. In a stock shell with a matching
thread and independent confirmation, discard the receipt and recover the caller view. Remove the
confirmation or change the thread and verify that the same read discloses nothing. Test omitting notes entirely. Native
transport remains open subject to §6. Read `CAP-DIST-context-and-playbooks` §2 and
`CAP-DIST-sync-and-transactions#task-continuity` before changing discovery.

### [AC-04] Preserve concurrent work and reject stale updates

- Given two writers at the same generation and revision,
- When both checkpoint the same note,
- Then one succeeds and one gets `CONTEXT_STALE` (exit 2).

Race two independent checkpoints and two stale edits to one assignment across linked worktrees.
Assert both independent updates survive and at most one same-revision edit succeeds. Interrupt before
replacement, reject an unsafe path, then retry after explicit refresh. Check the old or new complete
version survives. Reject delayed writes after replacement, retirement and reuse of a label.
Read `ADR-devkit-local-concurrency` §4, `global/intent/local-concurrency`, Priority and
`CAP-DLV-adaptive-development#unfinished-work-kept`. A retry costs a reread.

### [AC-05] Reconstruct an interrupted action

- Given a stopped actor and independent ownership evidence,
- When a Host previews a lost version and a checkpoint races apply,
- Then preview shows only generation and revision and stale apply exits 2 without mutating the note.

Save a checkpoint, edit a file and exit before saving again. Check the fresh Host confirms the old
actor stopped, verifies assignment and files, recovers the unsaved edit and identifies an unresolved
external effect before retrying. Have a delegate save revision 1 and stop while the Host has revision 0. Lose the receipt.
Run replacement and retirement separately. Verify each preview returns just the current version,
that a concurrent edit blocks apply and that a fresh check permits the intended operation. Repeat without notes and with another actor still running. Preserve
foreign changes and leave the unresolved action pending. Read `INV-request-ownership` §2 and
`ADR-adaptive-host-discretion` §4. Do not infer completion from a note.

### [AC-06] Resume without the store

- Given a fresh checkout without notes,
- When a Host verifies the durable handoff,
- Then it can name the next check and holds every action requiring missing files.

From another checkout, use only the SDD handoff or Adaptive project record and available sources.
Recover the original task, constraints, ownership, next action and verification steps. Flag a missing
unmerged file. Check Adaptive current context and sequence pointer on each existing update trigger.
Verify no command reads, removes or commits the sequence scratchpad. Read
`CAP-DLV-adaptive-development#current-context-record`, `CAP-DLV-adaptive-development#sequence-pointer`
and `CAP-DLV-adaptive-development#host-scratchpad`. Losing local detail may cost another investigation.

## 5. Manual recovery and privacy

### Evidence limits

- **Can the agent forget both the name and the ID?** Yes when the host supplies an independent,
  assignment-specific binding to the shell. Without that evidence, recover via a fresh brief.
  The synthetic check in the comparison shows why a saved thread match alone is ambiguous.
  No native host has passed the live recovery check here.
- **Where can a delegate read its brief?** In a private directory in the repository's common Git directory
  when its scope and sandbox permit the operation. A linked worktree need not have that access.
  Read-only agents need no writable directory. A missing store or denied operation leaves ordinary work usable.
- **What survived an interruption?** Only the last complete checkpoint, if any. The Host reconstructs the
  remainder from current sources and flags what cannot be established.

### Assignment lifecycle

#### Planning decisions

1. **Use one optional context per task.** Give each assignment, including the Host's, a separate current
   note. Keep the Host's decisions, open questions and outstanding assignments in its own note. A child sees
   its brief, applicable decisions and private progress. A returned report belongs to the Host only to
   the extent the brief permits. Use the original task object unchanged, even after a default change.
   No task allocation, lifecycle events, shared assignment ledger or new approval follows from notes.
2. **Separate the reminder from the read.** Include a short recovery step in the development constitution
   and opted-in briefs. On losing context, reload the required guidance. Before the next consequential
   action on assigned work, try `uv run devkit context refresh` if using notes or recover the current
   brief directly. A caller that forgot even the assignment name can start there. Loading guidance, ordinary
   intake and repeated refresh never create, select, resume or update work.
3. **Require current assignment evidence.** After verifying the active request the authorized Host uses
   `uv run devkit context bind` with the active continuation, project, request reference, source worktree,
   assignment, readable name, role, scope, completion condition and brief. Make a fresh nonsecret generation
   for that binding. Give the scoped receipt to the assigned caller through its existing handoff.
   A receipt identifies the assignment and generation. It grants no rights. For an ordinary child,
   send the brief first. Bind only after the child can report its distinct caller identity through the
   existing handoff channel. Only an authorized Host may provision a reader's brief, and only where the batch allows writes. With no exchange, keep the brief
   alone. Do not guess a future child ID or require a delegate to write.
4. **Use a native match only when proven.** For argument-free refresh the host must independently supply
   the current receipt to that caller's shell, rotate it at reassignment and exclude inheritance by siblings.
   Match its project, worktree, task, assignment, generation and separate native caller identity to the
   stored binding. An integration could supply a scoped value on each tool call. Re-reading an old value
   from the notes, inheriting a parent environment or finding a single matching thread is insufficient.
   Treat `CODEX_THREAD_ID` as a candidate. Never use a shared session ID, PID, branch, name, newest note
   or previous lookup as proof. Leave the native route off where those conditions are unverified.
5. **Recover explicitly elsewhere.** With no unique match give only the next verification step, without
   listing candidates or private fields. A delegate gets the Host to confirm or reissue the current brief.
   For example, on stock Codex with a distinct thread but no assignment channel, use
   `uv run devkit context refresh --confirm`. Supply the original continuation from the handoff or
   project record, the independently checked live request, source worktree and current assignment
   (the Host's own slot is always `host`). Check the observed shell thread, role and exact scope against
   the binding. This reads the current version without a remembered receipt, name or launcher.
   A delegate needs the Host's current confirmation. If there is no distinct caller or original evidence,
   use the reissued brief and ordinary recovery. Hold unverified actions, never restart intake.
6. **Checkpoint deliberately.** Use `uv run devkit context checkpoint` with the last observed generation
   and revision, writing only the caller's allowed fields. Save a changed decision before relying on an
   old next step, when delegating or before leaving long work. Record the current instruction, scope and
   rationale at its source, or locally if only spoken. Replace an invalidated next step in that same update
   with the check now needed. Show unresolved questions, current progress and one next action on refresh.
   Keep evidence links available on demand. Check returned reports against the latest instruction before reuse.
   Example: after “leave the index alone”, replace “stage the edit” with “inspect the unstaged diff”.
   A read-only delegate gets its brief and permitted reports from the Host and never checkpoints.
   If a batch forbids writes, use the brief alone until all readers finish and the comparison passes.
7. **Keep one copy per assignment across worktrees.** Use a dedicated, untracked
   `<git-common-dir>/devkit-context/` store, separate from Adaptive boundaries and sync.
   Validate the repository and permitted worktree before lookup. Derive safe file keys from the project,
   original task and stable assignment, never raw names or paths. Use private directories and files, refuse
   links and malformed or unknown formats, keep secrets, personal data and transcripts out of inputs and logs.
   Scope isolation is a command and briefing contract within one user's project. It cannot protect against
   arbitrary same-user filesystem reads. Never widen a sandbox or silently create a second store.
8. **Prevent stale writes.** Serialize mutations of the same assignment. Reread and compare the caller,
   generation and revision under the lock, then atomically replace that file. Checkpoints cannot create
   records or change bindings. Use independent files for unrelated updates. Refresh reads one complete
   version without creating a lock. For replacement, confirm the former actor has stopped, check
   ownership and original evidence, then explicitly rebind the same assignment with a fresh generation
   and the approved scope. If a checkpoint went unreported or the receipt was lost, the authorized Host can use
   `bind --replace --preview` or `retire --preview` with the verified original continuation, ownership,
   exact request and assignment, independently checked previous actor and confirmation of its stop.
   Return only the matched generation and revision, never private content. Reject ambiguity and
   recheck the pair under lock at apply. A failed comparison requires a fresh review.
   A surviving note alone proves none of those things. Preserve progress for
   the same authorized role only, narrowing the brief before sharing if access changed. Reject late
   writes even after deletion, rebinding or name reuse. Retire the specific binding on completion.
   Preserve needed conclusions first. Remove only the corresponding disposable note on authorized retirement.

#### Recovery and handoff

On an unexpected exit, refresh a still-verified assignment. In a fresh thread, establish the original
request, task, actor, ownership and source from independent records before reconnecting. Check Git history,
index, dirty and untracked files, actual file contents, active workflow state and any available effect
receipts before retrying. Respect published ownership under `INV-request-ownership`. Report uncertain
effects and missing changes. Hold an unsafe retry until reconciled. Leave unrelated work untouched.

Keep durable facts where the next checkout can use them. For an SDD Unit use the proposal or spec,
its existing records and handoff. For session work carry the original evidence and needed facts in
the ordinary handoff without creating a Unit. For Adaptive, update `.devkit/adaptive-dev.md` at pause,
handoff, failure with unfinished work and landings that matter to a later session. Use the existing
single writer, reread and preserve unrelated entries. No command writes that record. Keep source,
ownership, dirty or unmerged work, latest constraints, recovery action and run/verification instructions.
Link durable rationale at its source. Verify the destination before retiring anything needed. Avoid
copying intermediate history or synchronizing every note.

**Adaptive sequence exception.** Keep the one sequence pointer in current context. Leave all Host working
notes for a batch sequence in its existing ignored scratchpad, which no command reads and only the user
removes. Do not checkpoint sequence content here. Recover that work from current context and Git.
The Host still chooses whether and how to delegate, check or keep optional notes.

#### Ownership and alternatives

Keep the common command in the existing `devkit-dist` project feature alongside task resolution. Reuse
the resolver for supplied continuation evidence. Separate CLI parsing from checked updates and storage.
The development bundle owns workflow-specific advice. No new feature edge or package is needed.
`MAT-agent-working-context-evidence` covers the minimum change and
the selected structure. The user's request fixes the direction. Reliability outranks a faster implicit
match. Local binding details remain reversible and change no accepted decision.

## 6. Rollout and measurement

Keep unsupported hosts on explicit recovery. Before enabling a native route, demonstrate the live cases
below for that host and version with hooks off and record the evidence. A synthetic pass cannot establish
native continuity. Disable a route that loses its proof. The Host takes the comparative baseline before
rollout and repeats the same long task at completion, with and without compaction. Count missed corrections,
forgotten work and wrong resumptions, and record time and tokens including capture and cleanup. Compare
completed runs at equal evidence requirements. Report ties and gaps without claiming improvement.

