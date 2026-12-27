---
title: Keep completed specs out of routine development lookup
summary: "Read when deciding what knowledge to carry into docs at completion, where to look for current information or how much value to place on old work logs."
---

# Keep completed specs out of routine development lookup

Subject: spec-history
Owning area: none
Scope: all
Choice: #situation
Choice: #priority
Choice: #left-open
Choice: #ask-first
Basis: `ADR-devkit-spec-history` §4 records the project owner's priorities for current knowledge and completed work. `ADR-documentation-purpose` §4 gives the goal of making project knowledge useful in development.

## Purpose

Advances: global/intent/documents-in-development

## Situation

An agent finishes a task or starts a later change. A designer decides how much
ordinary development should depend on completed specs.

## Priority

Keep `docs/` current so later work can start there. Treat completed specs as logs
for occasional historical questions. Loss of those logs is acceptable, with no
bound stated on the cost of reconstructing past work. Existing retention rules apply.

## Left open

None stated.

## Ask first

Ask the project owner before a change that reverses the priority, passes the accepted cost or removes a choice left
open. Requiring a search through past plans to recover a current contract would cross that line.

## Examples

- Ordinary case. Update a command's reference when its default changes. Consult a past
  review to find out how that change was tested (`ADR-devkit-spec-history` §4).
- Boundary case. A proposal depends on a completed spec. Its ID still serves as
  completion evidence for scheduling (`CAP-DLV-backlog-and-milestones` §3.3).
