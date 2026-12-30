---
title: Active delegation under explicit kit-orchestrate
summary: Read before keeping work with the coordinator of an explicit /kit-orchestrate or widening what it may keep; states that hands-on work is handed off even when that takes longer.
---

# Active delegation under explicit kit-orchestrate

Subject: delegation
Scope: explicit
Choice: #situation
Choice: #priority
Choice: #left-open
Choice: #ask-first
Basis: `ADR-active-orchestrate-delegation` §4 makes active delegation the only behavior. Section 5 records the extra time and token use the owner accepts. `ADR-orchestrate-fewer-limits` §4 replaces the fixed limits on repairs and reader comparisons and leaves active delegation in force. The project owner chose to keep the coordinator focused on the whole task through delegation.

## Purpose

Advances: global/intent/orchestration-purpose

## Situation

A user invokes `/kit-orchestrate` on a host with subagents, and no assignment or workflow sets a tighter limit
(`CAP-DIST-essential-bundle#outside-limits`). The choice returns whenever the coordinator could finish a piece of
hands-on work sooner itself. It also returns when a change to the skill, the shared stance or a rule would widen what
the coordinator keeps.

## Priority

Handing off hands-on work comes before finishing a small task sooner or with fewer tokens. The owner accepts that a very
small task can take longer than inline work and that more subagents use more tokens, no bound stated.

## Left open

The coordinator judges which quick lookups it needs to split the task, whether a repair still makes progress, which
available subagent replaces a missing one and when deeper nesting has a clear benefit (`ADR-orchestrate-fewer-limits`).

## Ask first

Ask the project owner before a change that reverses the priority, passes the accepted cost or removes a choice left
open. Examples: the coordinator keeps any fix below a size or time limit; the skill gets a mode or level; repairs or
lookups get a fixed number; several smaller edits that together let a whole small fix stay with the coordinator.

## Examples

- Ordinary: one subagent gets the cause, the fix and the test of a small defect as one unit
  (`CAP-DIST-essential-bundle#active-delegation`, `CAP-DIST-essential-bundle#unit-size`).
- Boundary: the coordinator does a single trivial action itself when the brief would take longer than the action.
  Several in a row are handed off together, and a small fix with its test is no such action
  (`CAP-DIST-essential-bundle#active-delegation`).
