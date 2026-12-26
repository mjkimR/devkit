---
id: ADR-direct-scout-discovery
title: Give Scouts open evidence questions directly
summary: "For SDD document discovery, we allow direct read-only Scout assignments before decision lookup is complete, to avoid duplicating that search, accepting caller review of the decisive sources."
status: accepted
created_at: 2026-12-26
proposal: SPEC-direct-scout-discovery
supersedes: [ADR-decision-context, ADR-sdd-delegation-depth]
---

# [ADR-direct-scout-discovery] Give Scouts open evidence questions directly

## 1. Context & Problem Statement

A caller has to discover decisions to brief the role that could discover them.
A file may lead to a shared owner while a different entry holds the exception.

## 2. Decision Drivers

- Give the caller useful evidence without requiring it to repeat the whole search.
- Keep one accountable decision maker and preserve consumer exceptions.

## 3. Considered Options

- **Complete lookup first.** Preserves uniform briefs but duplicates discovery.
- **Interpose a specialist.** Moves synthesis to another role and adds a handoff.
- **Direct evidence questions (selected).** Scouts can follow independent leads while the caller checks applicability.

## 4. Decision Outcome

The project owner chose direct Scout discovery and ruled out an intermediary for this work.
The caller can divide the search without dividing authority.

Supersedes in part `ADR-decision-context`: the requirement in §4 to complete decision lookup and supply its results before briefing a Scout solely to find that evidence.

Supersedes in part `ADR-sdd-delegation-depth`: the option in §4 to use an intermediary for SDD document discovery.

- The Host or current activity worker assigns document questions directly to Scouts where permitted.
  → `CAP-DLV-delivery-roles#direct-document-discovery` (MUST).
- An early evidence request can carry an open question and known constraints before lookup is complete.
  → `CAP-HARN-agent-guidance#purpose-and-decisions-in-a-brief` (MUST).
- The caller reconciles the evidence and checks decisive clauses and exceptions before decisions and substantive briefs.
  → `CAP-HARN-agent-guidance#decisions-before-choices` (MUST).

General SDD delegation has no fixed depth. The other brief and review duties stand, including
`CAP-DLV-proposal-planning#moonshot-brief`. The lookup in `ADR-decision-discovery` §4 still applies.

## 5. Consequences

Callers retain verification work and can miss a consumer if the questions omit an entry.
They can reuse verified discovery within unchanged scope. No time or token saving is assumed.

## 6. Confirmation

`packages/devkit-development/tests/integration/bundles/test_settled_decisions_lookup.py` exercises retrieval.
Review the caller's decision against each decisive source and its exceptions.
