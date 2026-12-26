---
title: Protect local work under one person's direction
summary: "Read when deciding whether concurrent sessions should block a proposal, workspace creation or an update to existing work."
---

# Protect local work under one person's direction

Subject: local-concurrency
Owning area: delivery
Scope: all
Choice: #situation
Choice: #priority
Choice: #left-open
Choice: #ask-first
Basis: `ADR-devkit-local-concurrency` §4 records the project owner's choice of scope and safeguards.

## Situation

One person runs several sessions. A designer is deciding whether a sign of other
work justifies interrupting a session or refusing an operation.

## Priority

Favor inexpensive local checks. Prevent duplicate workspace creation, show the existing
path and protect changes made since the last read. Avoid inferring exclusive use of a
proposal from a local or remote branch. Leave work allocation to people or external tools.
Independent sessions may duplicate effort, with no bound stated.

## Left open

How to detect a change to the target and how to present the existing workspace are open.
Existing publication and approval rules apply until revised.

## Ask first

Ask the project owner before a change that reverses the priority, passes the accepted cost or removes a choice left
open. Examples include adding a service to track active sessions or assigning work to people.

## Examples

- Ordinary case. A second start would recreate a local worktree. Show its path and
  prevent the duplicate creation (`ADR-devkit-local-concurrency` §4).
- Boundary case. An old planning branch can outlive its session. When redesigning draft
  edits, distinguish that signal from a draft that changed after it was read. Today the
  published claim still applies (`INV-request-ownership#draft-claim`).
