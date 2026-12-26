---
title: Assess SDD coordination on its merits
summary: "Read before limiting SDD delegation by depth or excluding a coordinator from document discovery."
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

## Priority

Judge an authorized coordinator on its merits even when it adds a handoff. No cost bound stated.

## Left open

The activity owner decides whether the coordination helps in the particular case.

## Ask first

Ask the project owner before a change that reverses the priority, passes the accepted cost or removes a choice left
open. A fixed maximum chain or a mandatory intermediary would do so.

## Examples

- Ordinary case. Compare direct document searches with an authorized specialist coordinating scouts
  (`ADR-sdd-delegation-depth` §4).
- Boundary case. An implementer still performs its own assignment (`CAP-DLV-delivery-roles` §4.1).
