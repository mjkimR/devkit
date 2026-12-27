---
title: Try the UX writing guidance before relaxing checks
summary: "Read when a surface seems hard to describe with the UX contract and a namespace needs an exception."
---

# Try the UX writing guidance before relaxing checks

Subject: ux-rule-exceptions
Owning area: governance
Scope: all
Choice: #situation
Choice: #priority
Choice: #left-open
Choice: #ask-first
Basis: `ADR-reject-ux-rules-path-exclusion` §4 records the user's rejection of a path opt-out and the condition for reopening it.

## Situation

A surface outside conventional pages and forms appears to fit the UX document rules poorly.
A namespace-wide exception would also hide errors in documents the guidance can describe.

## Priority

Use guidance that works across surfaces. Reconsider an exception only when a real document shows a mismatch.
Authors may have to carry errors in the meantime. No cost bound stated.

## Left open

An evidenced mismatch can reopen the choice of an opt-out or a relaxed element kind. No outcome is preapproved.

## Ask first

Ask the project owner before reversing this priority, exceeding the accepted cost or removing a choice left open.
This includes making either UX check optional for a namespace on a hypothetical mismatch.

## Examples

- Describe a real-time viewport as a screen and an always-visible overlay as a panel
  (`CAP-GOV-spec-rules` §3.15).
- If the guidance cannot express an actual surface, record feedback with the document. Cite that evidence
  in a new proposal before changing the checks (`ADR-reject-ux-rules-path-exclusion` §4).
