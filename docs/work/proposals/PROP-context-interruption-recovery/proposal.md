---
id: PROP-context-interruption-recovery
title: Resume interrupted assignments without repeating completed work
summary: Recover after abrupt termination by checking saved progress against actual effects and current ownership before continuing.
status: draft
created_at: 2026-12-31
target_area: distribution/
priority: high
size: L
planning_effort: high
dev_effort: high
boundaries:
  owns:
    - distribution/
    - delivery/
  excludes:
    - docs/direction/decisions/
task_kind: feature
workflow: sdd-proposal
depends_on: [PROP-agent-working-context, PROP-context-corrections]
---

# [PROP-context-interruption-recovery] Resume interrupted assignments without repeating completed work

**Purpose.** After a forced quit or crash, a returning Host or replacement agent can recover enough context
to finish interrupted work. Assumed: Preserve verified progress and avoid repeating actions whose effects
may already have occurred, even when the old conversation is unavailable.

## 1. Background & Hypothesis

A process can die after creating a commit but before recording success. A replacement following the last
saved next action could repeat the operation. A Host can also disappear while its children keep working.
Adaptive already asks the Host to check actual worktrees, source revisions, ownership and interrupted results
(`.agents/skills/adaptive-dev/references/current-context.md:60-77`). SDD requires original continuation
evidence (`.devkit/managed/development/context/sdd.md:32-42`). Preserve both checks across a change of thread.

## 2. Technical Spike Questions

- Which local storage and cleanup rules keep the last complete checkpoint available across process restarts,
  including a worktree change? What can still be established if transient data is gone?
- Which operations expose enough evidence to distinguish a completed effect from a pending or partial one?
- What proves the former writer stopped or handed off when the original host cannot report its status?

## 3. Proposed Design & Impact

Build on `PROP-agent-working-context` for checkpoints and `PROP-context-corrections` for revision checks.
Keep recovery usable without reminders, a shutdown handler or a surviving native thread ID.

1. Save at meaningful boundaries such as a correction, delegation, verified result or change of next action.
   For supported actions that could duplicate effects, persist intent and the expected evidence before acting,
   then record the observed outcome. Publish complete local snapshots atomically. Keep the previous valid
   snapshot through an interrupted write. Do not roll back a newer closure or correction on fallback.
2. Offer a read-only recovery check, for example `devkit context recover`. With a verified existing binding,
   inspect that assignment. A new Host can discover minimal project-local candidates by task and working
   source without recalling an opaque ID. Require original request and ownership evidence before revealing
   private progress or attaching a replacement. Never select solely by recency, PID, tag or directory.
3. Check task status, scope, current instructions and assignment revision against live workflow records.
   In SDD check the Unit, worktree and actual stage. In Adaptive check the project checkpoint, boundaries
   and workspace when present, including requests without a workspace. Compare Git history, dirty paths,
   artifacts and relevant external receipts. Preserve unrelated edits and identify surviving children.
4. Distinguish verified completion, unfinished work and uncertain effects. Skip verified work, give the
   next safe step for unfinished work and require inspection before retrying an uncertain operation.
   If the checkpoint is missing or damaged, report what evidence survives and which facts need confirmation.
   Never present an older plan as current when newer instructions cannot be verified.
5. Separate inspection from explicit takeover. Confirm the prior writer stopped or handed off, recheck
   ownership and revision atomically on rebind and invalidate the old writer. Leave active siblings alone.
   A paused task follows its normal resume procedure. Closed, returned or completed work stays retired.

## Non-Goals

No transcript archive, automatic replay of arbitrary commands, new approvals, guaranteed recovery of
unsaved conversation or recovery after losing all local data and independent evidence.

## 4. Lifecycle & Retirement Criteria

Force-stop a Host and a child separately before an action, after its effect but before recording success,
and during a checkpoint write. Restart in both the original and a fresh thread without hooks. Use a local
test commit as an observable effect. Verify one intended commit, preserved dirty edits and completion of
remaining work. Repeat recovery to check for duplicate effects. Compare repeated steps and time to verified
completion with manual reconstruction.

Exercise SDD and Adaptive, including no workspace, a surviving child, racing replacements, changed instructions,
a closed assignment, ambiguous candidates, missing or corrupt storage and an unverifiable external effect.
Require one writer, no stale result acceptance and no blind retry. Report the last verified boundary and
any lost progress. A blanket refusal to continue recoverable work fails the check.
