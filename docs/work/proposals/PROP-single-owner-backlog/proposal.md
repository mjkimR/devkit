---
id: PROP-single-owner-backlog
title: Replace proposal claims with local safeguards
summary: "Let one person manage proposals locally without branch claims. Prevent duplicate workspaces and protect changes made since the last read."
status: draft
created_at: 2026-12-27
target_area: behavior/capabilities/delivery/
priority: high
size: L
planning_effort: medium
dev_effort: medium
boundaries:
  owns:
    - packages/devkit-development/
    - packages/devkit-docs/
    - packages/devkit-agt/
    - docs/behavior/
    - docs/direction/invariants/delivery/
    - docs/decisions/records/
    - docs/reference/
  excludes:
    - extensions/devkit-viewer/
task_kind: feature
workflow: sdd-proposal
---

# [PROP-single-owner-backlog] Replace proposal claims with local safeguards

**Purpose.** One person directing several sessions should be able to work locally without
coordinating assignments through Git. Catch duplicate workspace creation and stale writes cheaply.
Blocking an edit until someone cleans up an idle branch would still get in the way.

## 1. Background & Hypothesis

A branch may outlive the work. A separate clone may hold unpublished work.
Neither case tells the operator whether a session is active. The following paths under
`packages/devkit-development/src/devkit_spec/features/` use branch presence today.

| Entry | Effect | Evidence |
| --- | --- | --- |
| Backlog and direct acceptance | Refuse an otherwise eligible draft | `proposals/usecases/backlog.py:62`, `proposals/usecases/accept.py:178` |
| Extend or adopt a proposal | Refuse a matching activity branch | `proposals/usecases/scaffold.py:523`, `proposals/services/adoption.py:168–179` |
| List drafts | Display a draft as reviewing | `proposals/services/planning.py:33` |

Worktree creation already checks the local path and branch. It also queries configured
remotes (`packages/devkit-agt/src/devkit_agt/features/worktree/usecases/lifecycle.py:270–295,351–389`).

## 2. Technical Spike Questions

- Which existing source comparisons cover each write, including edits an agent makes by hand?
- Which publication and retry steps protect a real transition independently of a draft claim?
  Which steps can disappear with the claim?

## 3. Proposed Design & Impact

Apply `ADR-devkit-local-concurrency` §4 across Backlog, Planning and pickup.
Retire branch-based claims together with the dedicated claim commit, preflight fetches,
remote probes and atomic publication requirements whose sole purpose is establishing a claim.
Use the actual proposal state for eligibility. Present real work discovered on a branch
with its source. Keep worktree reuse explicit.

Revise `INV-request-ownership`, its model and `shared-backlog` together. Trace affected
clauses of `ADR-request-ownership-cases` and `ADR-shared-request-ownership` through
`CAP-DLV-backlog-and-milestones`, proposal commands, next-work guidance and tests.
Record partial replacements at handoff. Preserve actual source identity, history, approvals
and checks against overwriting work during integration or cleanup.

## Non-Goals

- Assigning work between people, tracking session liveness or promising cross-clone exclusion.
- Changing the division of work among agents within one task or adding a team mode.

## 4. Lifecycle & Retirement Criteria

Keep existing rules in force until their replacements, guidance and tests agree.
Existing branches and unfinished work must remain available for explicit continuation.
Verify migration with a stale remote-tracking branch, an idle local worktree and a changed draft.

## Acceptance Criteria

### [AC-01] A branch alone cannot reserve a proposal

For an otherwise eligible draft, repeat the operations in §1 with and without a matching
local or fetched branch. The operator sees the same draft state and eligibility without
a network check for competing work. Include queued adoption, splitting and next-work
recommendations. A real non-draft state still prevents draft edits. Independent sessions
may duplicate effort. The presentation of branch evidence stays open.
Read `ADR-devkit-local-concurrency` §4 and `INV-request-ownership#draft-state` before changing this rule.

### [AC-02] A second start preserves the existing workspace

When an agent starts the same local worktree twice, the second attempt identifies the
existing path and creates nothing. Confirm its files and branch tip are unchanged.
The operator can explicitly continue it. A branch without a checkout still cannot be
overwritten. Choose the recovery wording under `ADR-devkit-local-concurrency` §4.

### [AC-03] A stale writer preserves newer work

Have two sessions read the same source. After one changes it, the other must detect the
change before replacing, accepting or deleting it. Verify the newer contents survive and
the agent can reread and reconsider. Keep unrelated work independent. Choose a local
comparison appropriate to each operation and document the limits of manual edits.
Read `ADR-devkit-local-concurrency` §4 and `INV-request-ownership#single-publication`
before changing any publication check.
