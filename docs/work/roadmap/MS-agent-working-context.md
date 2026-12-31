---
id: MS-agent-working-context
title: Keep concurrent work aligned through context loss
summary: "The Host and delegated agents resume their own work after compaction or abrupt termination and act on the user's latest corrections without recalling opaque IDs."
status: planned
created_at: 2026-12-31
depends_on: []
proposals:
  - PROP-agent-working-context
  - PROP-context-selection
  - PROP-context-corrections
  - PROP-context-interruption-recovery
  - PROP-context-refresh-reminder
---

# [MS-agent-working-context] Keep concurrent work aligned through context loss

## Goal

Help a Host coordinate concurrent SDD and Adaptive work without carrying every investigation in conversation.
Keep long-running work consistent even when recovering settled decisions takes extra time and tokens.
Apply the bounded context principle in `ARCH-01-introduction-and-goals` §2 by recovering what affects each agent's next step.

## Exit condition

- After compaction, the Host and each delegated agent recover their own assignment and next step without recalling an opaque ID.
- After a forced quit, a returning or replacement Host can identify unfinished work, preserve surviving
  agents and continue from verified progress even in a fresh thread. Check actual effects before retrying.
  Report uncertainty when saved progress or ownership cannot be established.
- A Host can identify, group, switch and close independent work, including Adaptive work without a workspace.
  After recovery the Host sees outstanding decisions and the selected work without loading every agent's history.
  Closing an investigation preserves applicable conclusions and leaves the parent task and unrelated work intact.
- When the user changes one assignment, a late result from the old instructions requires revalidation.
  Unaffected agents can continue. Check this both with and without compaction.
- Each agent acts on the user's latest corrections. Stale notes and sibling agents' notes stay out of the recovered context.
- Where the agent host supports reminders, agents can receive an optional prompt to refresh their working context.
  Where reminders are unavailable, agents can identify that limitation and refresh manually.
- Evaluations compare equivalent long tasks with the prior workflow and show fewer departures from settled decisions.
  Compare a Host and concurrent delegates on the same corrections, interruptions and evidence requirements.
  Count missed corrections, lost work, duplicate effects and incorrect resumptions. Include capture, review and cleanup
  in elapsed time and token use. A run that simply stops before completing valid work does not qualify.

## Non-goals

- **Scope Excluded**: Global memory across tasks, a prescribed implementation and identical automation across agent hosts.

## Completion review

Decomposition: pending
Direct proposal work: pending
