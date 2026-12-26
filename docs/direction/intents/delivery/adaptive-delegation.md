---
title: Free choice of method in adaptive development
summary: Read before choosing how an adaptive Host works or making one way of working mandatory for it; states that the choice stays with the Host.
---

# Free choice of method in adaptive development

Subject: delegation
Scope: adaptive
Choice: #situation
Choice: #priority
Choice: #left-open
Choice: #ask-first
Basis: `ADR-adaptive-host-discretion` leaves orchestration to the Host and states when a fixed limit is justified.

## Situation

A user hands a goal to the Host in adaptive development. The choice returns for each piece of work, when the Host
decides how to do it. It also returns when a change to a rule, skill, template, command or shared text would make one
way of working mandatory for the Host. If the user invokes `/orchestrate`, `global/intent/explicit-delegation` applies
instead.

## Priority

Reaching the goal freely comes before a uniform procedure. The accepted cost is less uniform runs, no bound stated. A
fixed limit comes first only where breaking it surely wastes or loses work, and the decision that adds it names that
loss. A possible risk or a tidier process is not enough. The user asked for this direction (`SPEC-adaptive-shared-worktree`
section 1).

## Left open

Within those limits, the Host chooses the pattern, the subagents and their nesting, the worktrees, the boundary
records, the reviews and the order of work. A recommendation stays a recommendation.

This covers how the Host works, not what it may do. The user's goal, constraints and permissions, the verification the
project requires and truthful reports stay binding (`CAP-DLV-adaptive-development#role-boundaries`,
`CAP-DLV-adaptive-development#verified-landing`, `CAP-DLV-adaptive-development#truthful-verification`).

## Ask first

Ask the project owner before a change that reverses the priority, passes the accepted cost or removes a choice left
open. Examples: every fix must go to a subagent; each fix needs a delegate's name, a boundary record or a review; several
smaller edits that together leave the Host no way to make a fix itself.

## Examples

- Ordinary: the Host makes a small fix and runs its test itself, or hands both to a subagent
  (`CAP-DLV-adaptive-development#host-discretion`).
- Boundary: two agents need the same file in one worktree, so they edit it one after the other
  (`CAP-DLV-adaptive-development#one-writer-per-file`).
