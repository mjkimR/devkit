---
id: MS-unified-development
title: Choose a development approach per task
summary: "Teams adopt SDD and Adaptive together, choose an approach at pickup and share a backlog and work history."
status: done
created_at: 2026-12-22
depends_on: []
---

# [MS-unified-development] Choose a development approach per task

## Goal

Make delivery workflow orchestration in the agent-first harness of `ARCH-01-introduction-and-goals`
a single optional capability. A team should decide once whether to use development workflows and
then choose how to carry out each task without changing its installation.

Teams can defer a request before deciding how to deliver it. A later session should be able
to follow it from the backlog into a shared workspace and recover the reasoning behind the result.

## Exit condition

- A team using only Adaptive can capture, prioritize, revisit and finish deferred requests across
  sessions without entering SDD. Both approaches can find the same outstanding work by milestone.
- Picking up a request under either approach preserves its context and leaves no duplicate open item.
- A team can find active, paused and completed work recorded under `specs/` across both approaches.
  A later session can identify the approach, resume unfinished work or inspect a completed result.
- Both approaches expose identity and status through `spec.md`. Adaptive teams can organize the
  body freely and skip the workspace for small immediate tasks. SDD approvals and lifecycle
  checks remain scoped to SDD work.
- After a proposal leaves the queue and Adaptive context changes, a later session can still
  explain the outcome, find outstanding feedback and tell which decisions to revisit and why.
- A project can enable both approaches together or use the rest of devkit without either.
- Ordinary requests follow the project default. Either explicit entry can start a new task under
  either default. Resuming work preserves its original approach and verification obligations.
- Teams upgrading from either approach or both can retain their settings, local guidance and work
  in progress. They can identify and resolve conflicts before changes take effect.

## Non-goals

- Combine the two delivery lifecycles or convert active work between them.
- Require development workflows for projects that only consume other devkit capabilities.

## Completion review

Decomposition: confirmed
Direct proposal work: confirmed
