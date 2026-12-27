---
title: Keep recurring decisions where agents apply them
summary: "Read before deciding where to keep a recurring human answer or when an agent needs a separate technical decision record."
---

# Keep recurring decisions where agents apply them

Subject: recurring-decisions
Owning area: documents
Scope: all
Choice: #situation
Choice: #priority
Choice: #left-open
Choice: #ask-first
Basis: The project owner explicitly chose direct Intent for recurring human decisions across devkit, including SDD and Adaptive. `ADR-documentation-purpose` §4 gives the goal of making decisions easy for agents to find and apply.

## Purpose

Advances: global/intent/documents-in-development

## Situation

A person settles a choice for future work. An agent needs to apply it later, even after the original work ends.

## Priority

Keep the human decision in Intent so agents can act on it without requiring another record of the same answer.
Keep current rules and their strength at their owners. Retain separate technical rationale when it matters for
future decisions. The owner places little value on completed work logs. No cost bound stated.

## Left open

No additional freedoms stated. Existing ADR sources remain valid.
Review each topic when it changes.

## Ask first

Ask the project owner before a change that reverses the priority, passes the accepted cost or removes a choice left
open. Requiring a second record for every answer would reverse this priority.

## Examples

- A person sets a recurring preference. Record the choice and stated reason directly
  (`CAP-DOCS-documentation-ownership#sourced-statements`).
- A one-off exception stays with the task. If the owner changes the choice for future
  cases, update the affected part of the record and its contracts
  (`CAP-DOCS-documentation-ownership#temporary-exceptions`,
  `CAP-DOCS-documentation-ownership#lasting-revisions`).
- A record contradicts its source. Follow the decision in force and correct the record.
  If the owner changes a decision in an accepted ADR, record it in a superseding ADR.
  For a partial change, keep unaffected clauses and cite both sources,
  as `global/intent/sdd-delegation-depth` does for document discovery
  (`ADR-decision-ledger` §4, `CAP-DOCS-documentation-ownership#source-before-record`).
- One rule now answers the choice everywhere. Retire the record in place and remove
  its adoptions. Remove or redirect incoming purpose links to avoid a missing parent
  (`CAP-DOCS-document-lookup` §3.11).
