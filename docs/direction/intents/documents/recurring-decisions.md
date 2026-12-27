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
Basis: The project owner explicitly chose direct Intent for recurring human decisions across devkit, including SDD and Adaptive.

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
- The choice reverses an accepted ADR. Preserve its supersession history under `ADR-decision-ledger` §4.
