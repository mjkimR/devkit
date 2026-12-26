---
title: Stay in control without following every step
summary: "Read when deciding what people need to see during delegated work and when to ask them to intervene."
---

# Stay in control without following every step

Subject: human-interaction
Owning area: delivery
Scope: all
Choice: #situation
Choice: #priority
Choice: #left-open
Choice: #ask-first
Basis: `ADR-devkit-human-interaction` §4 records the project owner's choice about attention and control.

## Situation

A designer is deciding how a person can follow a changing plan or review a proposal
without tracking every step the agents take.

## Priority

Ask less of people while preserving their ability to understand and redirect the work.
Keep the current direction easy to inspect on demand, with no bound stated on that effort.

## Left open

The presentation and its default visibility are open. A compact diagram could show the goal,
constraints, current choice and anything needing attention. Existing approvals still apply.

## Ask first

Ask the project owner before a change that reverses the priority, passes the accepted cost or removes a choice left
open. Examples include requiring confirmation of every planning update or hiding a change of direction until completion.

## Examples

- Ordinary case. A planner spots a conflict with a constraint and explores another option.
  The person can see why the plan changed without having to acknowledge the update
  (`ADR-devkit-human-interaction` §4).
- Boundary case. A person views a proposal while Planning is underway. If acceptance requires
  their approval, viewing the proposal leaves that decision open
  (`CAP-DLV-project-policy#decision-boundaries-and-task-intent`).
