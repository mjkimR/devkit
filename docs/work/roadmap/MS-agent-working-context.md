---
id: MS-agent-working-context
title: Preserve task decisions across context compaction
summary: "The Host and delegated agents resume their own work after compaction and act on the user's latest corrections without recalling opaque IDs."
status: planned
created_at: 2026-12-31
depends_on: []
proposals:
  - PROP-agent-working-context
  - PROP-context-refresh-reminder
---

# [MS-agent-working-context] Preserve task decisions across context compaction

## Goal

Keep long-running work consistent even when recovering settled decisions takes extra time and tokens.
Apply the bounded context principle in `ARCH-01-introduction-and-goals` §2 by recovering what affects each agent's next step.

## Exit condition

- After compaction, the Host and each delegated agent recover their own assignment and next step without recalling an opaque ID.
- Each agent acts on the user's latest corrections. Stale notes and sibling agents' notes stay out of the recovered context.
- Where the agent host supports reminders, agents can receive an optional prompt to refresh their working context.
  Where reminders are unavailable, agents can identify that limitation and refresh manually.
- Evaluations compare equivalent long tasks with the prior workflow and show fewer departures from settled decisions.
  Results include elapsed time and token use.

## Non-goals

- **Scope Excluded**: Global memory across tasks, a prescribed implementation and identical automation across agent hosts.

## Completion review

Decomposition: pending
Direct proposal work: pending
