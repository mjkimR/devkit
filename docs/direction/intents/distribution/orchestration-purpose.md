---
title: "Keep the coordinator focused on the whole task"
summary: "Read when splitting work or preserving the coordinator's decisions across long tasks and context compaction."
---

# Keep the coordinator focused on the whole task

Subject: orchestration-purpose
Owning area: none
Scope: all
Choice: #situation
Choice: #priority
Choice: #left-open
Choice: #ask-first
Basis: The project owner ranked preserving the coordinator's overall context first and reducing elapsed time second. The owner identified quality checks as a purpose of particular roles such as reviewers.

## Situation

A designer or coordinator decides how to divide work among agents, what can run
together and which details the coordinator needs to make the next decision.
On long tasks, that decision may come after several handoffs or context compaction.

## Priority

Preserve the coordinator's grasp of the goal, constraints and decisions first,
so later actions still follow the user's latest direction. Reduce elapsed time
second. Delegation can serve the first priority even when work is sequential
and the handoff takes extra time or tokens. No cost bound stated.
Quality checks belong to roles assigned that work, such as reviewers.

## Left open

The applicable workflow and assignment determine who can delegate and which
checks are required. The priority leaves room to choose how to keep the evidence
needed for decisions available without carrying every intermediate detail.
Whether to keep separate task notes and how to recover them remain open.

## Ask first

Ask the project owner before a change that reverses the priority, passes the accepted cost or removes a choice left
open. For example, a faster handoff that routinely hides unresolved conflicts
from the coordinator would reverse the priority.

## Examples

- A coordinator delegates a lengthy log investigation before choosing a fix.
  After compaction, a short note points back to the user's correction and the
  unresolved finding. The coordinator checks both before acting, avoiding a
  fix the user already ruled out.
- Two agents investigate independent questions in parallel. Each returns a conclusion,
  its evidence and any uncertainty. The coordinator can compare both against the
  original goal (`CAP-DIST-essential-bundle#orchestration-stance-wording`).
- An independent reviewer checks for omissions when the task calls for review.
  Delegating an investigation alone creates no additional review step
  (`CAP-DIST-essential-bundle#review-timing`). SDD keeps its required checks
  (`CAP-HARN-agent-guidance#orchestration-stance-as-base`).
