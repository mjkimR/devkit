---
title: Resolve documentation drift from settled intent
summary: "Read when code and documentation disagree to decide what to correct and when to ask about intent."
---

# Resolve documentation drift from settled intent

Subject: documentation-drift
Owning area: none
Scope: all
Choice: #situation
Choice: #priority
Choice: #left-open
Choice: #ask-first
Basis: `ADR-reconcile-settled-intent` §4 records the project owner's choice for drift across devkit. `ADR-delegated-work-control` §4 sets the goals of agent discretion and fewer demands on people while preserving their intent.

## Purpose

Advances: global/intent/human-interaction
Advances: global/intent/agent-autonomy

## Situation

An agent finds that code and documentation disagree during development or review.

## Priority

Use the decision in force to correct stale documentation or fix code that violates intent within authorized work.
Avoid asking people to decide again. Checking applicability takes effort, with no bound stated.

## Left open

Agents choose how to make an authorized correction. Scope and separate approvals still apply.

## Ask first

Ask the project owner before a change that reverses the priority, passes the accepted cost or removes a choice left
open. Ask about intent only if it remains unclear which side is wrong or the original intent would have to change.

## Examples

- A decision sets a timeout of 30 seconds. The code uses 30 and the guide says 10. Correct the guide.
  If the code uses 10 instead and the guide says 30, fix the code (`CAP-DOCS-documentation-ownership#reconciling-drift`).
- A sweep finds the same mismatch. Recommend the correction and leave disposition to the user.
  The sweep applies nothing (`CAP-DLV-maintenance-sweep#exit-without-application`).
