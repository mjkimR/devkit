---
title: Assess SDD coordination on its merits
summary: "Read before limiting SDD delegation by depth in Planning or Development."
---

# Assess SDD coordination on its merits

Subject: delegation
Scope: sdd
Choice: #situation
Choice: #priority
Choice: #left-open
Choice: #ask-first
Basis: `ADR-sdd-delegation-depth` §4 records the project owner's choice to remove the fixed SDD limit.

## Situation

An SDD activity owner weighs direct assignments against an authorized intermediary in Planning or Development.
For document discovery use `global/intent/direct-scout-discovery` instead.

## Priority

Outside document discovery, judge an authorized coordinator on its merits even when it adds a handoff. No cost bound stated.

## Left open

The activity owner decides whether the coordination helps in the particular case.

## Ask first

Ask the project owner before a change that reverses the priority, passes the accepted cost or removes a choice left
open. A fixed maximum chain or a mandatory intermediary would do so.

## Examples

- Ordinary case. A worker can commission an authorized nested review regardless of depth
  (`ADR-sdd-delegation-depth` §4).
- Boundary case. An implementer still performs its own assignment (`CAP-DLV-delivery-roles` §4.1).
