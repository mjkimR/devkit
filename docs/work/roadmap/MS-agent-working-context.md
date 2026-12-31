---
id: MS-agent-working-context
title: Keep concurrent work aligned through context loss
summary: "The Host and delegated agents resume their own work after compaction and act on the user's latest corrections without recalling opaque IDs."
status: planned
created_at: 2026-12-31
depends_on: []
proposals:
  - PROP-agent-working-context
  - PROP-context-selection
  - PROP-context-corrections
  - PROP-context-refresh-reminder
---

# [MS-agent-working-context] Keep concurrent work aligned through context loss

## Goal

Help a Host coordinate concurrent SDD and Adaptive work without carrying every investigation in conversation.
Keep long-running work consistent even when recovering settled decisions takes extra time and tokens.
Apply the bounded context principle in `ARCH-01-introduction-and-goals` §2 by recovering what affects each agent's next step.
Working notes are optional. Losing them can cost another investigation, but the existing workflows must
still support verification, handoff and completion.

## Exit condition

- After compaction, each agent recovers its own assignment and next step without recalling an opaque ID.
  When identity is uncertain, the agent asks for explicit reassignment before reading private notes.
  A read-only delegate can restart from its brief and identify what it needs to recheck.
- After an interruption, the Host can use surviving notes alongside Git, the working files and workflow
  records to find the next step. Progress since the last checkpoint may need to be reconstructed.
- The Host can group, inspect and close independent work, including Adaptive work without a workspace.
  The overview preserves outstanding decisions without loading every investigation. Closing one context
  preserves applicable conclusions and cannot redirect a delayed write to another.
- When the user changes one assignment, the Host communicates the correction or holds the affected work
  at the next boundary it controls. The Host rechecks late results and retained conclusions before reuse.
  Unaffected agents continue. Recovery excludes superseded actions and siblings' private notes.
- Where supported, a compaction hook can remind each recipient to refresh. With no signal, an assigned
  agent can discover the manual step and recover before acting without a prompt from the evaluator.
- A different checkout can resume handed-off work from the project's persistent records and available
  sources without access to local notes. Missing local changes remain explicit gaps.

### Evaluation

Before rollout, the Host records a baseline with the existing workflow. At completion review the Host
repeats the same long task with a Host and two concurrent delegates. Change one instruction, deliver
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
