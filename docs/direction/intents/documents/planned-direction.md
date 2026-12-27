---
title: "Record settled direction before scheduling work"
summary: "Read when deciding whether unbuilt behavior belongs in a proposal or can already be documented as planned."
---

# Record settled direction before scheduling work

Subject: planned-direction
Owning area: none
Scope: all
Choice: #situation
Choice: #priority
Choice: #left-open
Choice: #ask-first
Basis: The project owner kept the option to record settled direction in docs before scheduling implementation.

## Situation

An author knows what devkit should do in the future. The change might still be under
discussion or the owner might already have settled it independently of a proposal.

## Priority

Allow settled direction in `docs/` before anyone schedules the work.
Keep the distinction from live behavior visible. No further reason or cost bound stated.

## Left open

The owner can leave implementation unscheduled. Recording direction alone sets
no delivery date and grants no authority to start work.

## Ask first

Ask the project owner before a change that reverses the priority, passes the accepted cost or removes a choice left
open. Requiring a scheduled task for every planned rule would remove that option.

## Examples

- Ordinary case. Record an independently agreed behavior as a `[planned]` rule in a
  capability or invariant document, or use `status: planned` for a whole planned document
  (`CAP-DOCS-document-model#rule-markers`, `ADR-bare-planned-markers` §4).
- Boundary case. Keep a proposal's rule drafts in its `target-docs.md`. Approval alone
  does not publish them to `docs/` (`CAP-DLV-proposal-planning#planning-drafts-rule-changes-in-the-blueprint`,
  `ADR-blueprint-held-direction` §4).
