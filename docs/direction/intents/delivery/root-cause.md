---
title: "Repair the cause within the agreed scope"
summary: "Read when choosing how far to take a defect repair and when a proposed fix needs a decision from the owner."
---

# Repair the cause within the agreed scope

Subject: root-cause
Owning area: none
Scope: all
Choice: #situation
Choice: #priority
Choice: #left-open
Choice: #ask-first
Basis: The project owner chose to let agents repair causes directly within scope and reserved changes to intent or new external commitments beyond that authority.

## Situation

An agent can suppress a symptom, repair its cause or extend the design beyond the
observed defect. The owner wants routine fixes to proceed without another decision.

## Priority

Fix the demonstrated cause and matching cases within scope. Proceed with ordinary
reversible implementation choices. No cost bound stated.

## Left open

The agent chooses the repair within the task and existing contracts. A hypothetical
future use alone gives no reason to expand the task.

## Ask first

Ask the project owner before a change that reverses the priority, passes the accepted cost or removes a choice left
open. Bring an unsettled change to intent or a new external dependency outside delegated
authority to the owner before taking it on.

## Examples

- Ordinary case. A writer emits duplicate entries. Fix the writer and check for the
  same fault in other writers. Report matches outside scope. In SDD see
  `CAP-DLV-delivery-workflows#fault-repaired-at-its-origin` and
  `CAP-DLV-delivery-workflows#matching-faults-follow-scope`.
- Boundary case. Duplicates can also come from valid external input. Check the evidence
  before changing the writer. In SDD disclose uncertainty if the cause remains unclear
  (`CAP-DLV-delivery-workflows#cause-before-fix`).
