---
id: MS-agent-working-context
title: Keep concurrent work aligned through context loss
summary: "A Host can recover decisions and open work after compaction without recalling opaque IDs or managing notebooks for delegates."
status: planned
created_at: 2026-12-31
depends_on: []
proposals:
  []
---

# [MS-agent-working-context] Keep concurrent work aligned through context loss

## Goal

Help a Host coordinate concurrent SDD and Adaptive work without carrying every investigation in conversation.
Keep long-running work consistent even when recovering settled decisions takes extra time and tokens.
Apply the bounded context principle in `ARCH-01-introduction-and-goals` §2 by recovering what affects the Host's next step.
Working notes are optional. Losing them can cost another investigation, but the existing workflows must
still support verification, handoff and completion.

## Exit condition

- After compaction the Host can recover the latest direction and next check with bare refresh in
  the bound checkout. With uncertain identity the Host recovers from independent evidence.
  Delegates resume from their brief or request a fresh one. No delegate needs a note or receipt.
- After an interruption, the Host can use surviving notes alongside Git, the working files and workflow
  records to find the next step. Progress since the last checkpoint may need to be reconstructed.
- The Host can group, inspect and close independent work, including Adaptive work without a workspace.
  The overview preserves outstanding decisions without loading every investigation. Closing one context
  preserves applicable conclusions and cannot redirect a delayed write to another.
- When the user changes one assignment, the Host communicates the correction or holds the affected work
  at the next boundary it controls. The Host rechecks late results and retained conclusions before reuse.
  Unaffected agents continue. Recovery excludes superseded actions and other threads' notes.
- Where supported, a compaction hook can remind the Host to refresh. With no signal, the Host can discover the manual step and recover before acting without a prompt from the evaluator.
- A different checkout can resume handed-off work from the project's persistent records and available
  sources without access to local notes. Missing local changes remain explicit gaps.

### Evaluation

Compare Host-only notes with ordinary handoffs. Keep delegates on briefs in both runs.
At completion review, repeat the same long task with a Host and two concurrent delegates. Change one instruction, deliver
the old result late and check that unrelated work continues. Run with and without compaction.
Use the same evidence requirements and compare completed runs only. Count missed corrections, forgotten
work and incorrect resumptions. Demonstrate fewer departures from settled decisions and report elapsed
time and token use, including capture, review and cleanup. Report ties and missing evidence explicitly.

## Non-goals

- **Scope Excluded**: A shared assignment ledger, global memory across tasks, automatic checkpoint writes,
  continuous synchronization with project records, automatic crash recovery and identical host integrations.

## Completion review

Decomposition: pending
Direct proposal work: pending
