---
title: Free choice of method in adaptive development
summary: "Read before choosing how an Adaptive Host works or changing when a designer must read project Steering."
---

# Free choice of method in adaptive development

Subject: delegation
Scope: adaptive
Choice: #situation
Choice: #priority
Choice: #left-open
Choice: #ask-first
Basis: `ADR-adaptive-host-discretion` §4 leaves orchestration to the Host and limits fixed rules. `ADR-project-steering-reading` §4 makes one exception for the timing of project Steering. `ADR-delegated-work-control` §4 preserves the Host's discretion in Adaptive.

## Purpose

Advances: global/intent/agent-autonomy

## Situation

A user hands a goal to the Host in adaptive development. The choice returns for each piece of work, when the Host
decides how to do it. It covers the Host or a delegate setting direction for an outcome or facing a design
choice during a specific action, including on transfer or resume. It also returns when a change to a rule, skill, template, command or shared text would make one
way of working mandatory for the Host. If the user invokes `/kit-orchestrate`, `global/intent/explicit-delegation` applies
instead for the division of work. The design reading still applies.

## Priority

Reaching the goal freely comes before a uniform procedure. The owner accepts less uniform runs, no bound stated.
For design decisions, seeing every active project goal takes priority over freedom to schedule that read.
Each fresh deciding context reads all active project Steering and refreshes changed sources before reuse,
no bound stated. Every other fixed limit still requires a decision naming the waste or loss certain to follow
from breaking it. A possible risk or a tidier process is not enough. The user asked for this direction (`SPEC-adaptive-shared-worktree`
section 1).

## Left open

Within those limits, the Host chooses the pattern, roles, subagents and their nesting, worktrees, boundary
records, reviews and all other work order. General decision lookup and briefing methods remain recommendations.

This covers how the Host works, not what it may do. The user's goal, constraints and permissions, the verification the
project requires and truthful reports stay binding (`CAP-DLV-adaptive-development#role-boundaries`,
`CAP-DLV-adaptive-development#verified-landing`, `CAP-DLV-adaptive-development#truthful-verification`).

## Ask first

Ask the project owner before a change that reverses the priority, passes the accepted cost or removes a choice left
open. Extending the read to routine work or every worker changes this choice. Examples: every fix must go to a subagent; each fix needs a delegate's name, a boundary record or a review; several
smaller edits that together leave the Host no way to make a fix itself.

## Examples

- For a delegated outcome, read before defining success or choosing the first experiment
  (`CAP-DLV-adaptive-development#adaptive-design-input`).
- Correct a typo directly. If it exposes a design choice, read before framing alternatives
  (`CAP-DLV-adaptive-development#specific-action-design`).
- Ordinary: the Host makes a small fix and runs its test itself, or hands both to a subagent
  (`CAP-DLV-adaptive-development#host-discretion`).
- Boundary: two agents need the same file in one worktree, so they edit it one after the other
  (`CAP-DLV-adaptive-development#one-writer-per-file`).
