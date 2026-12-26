---
id: ADR-decision-discovery
title: Trace governing clauses from the effects of a change
summary: For settled decision lookup, we trace what each affected actor can do and use lexical search only as a supplement, to recover exceptions across languages without loading a model, accepting extra source reads when links are incomplete.
proposal: SPEC-decision-discovery
status: accepted
created_at: 2026-12-26
---

# [ADR-decision-discovery] Trace governing clauses from the effects of a change

Superseded in part by `ADR-direct-scout-discovery`: the word search fallback in §4, including retries.

## 1. Context & Problem Statement

A brief can name an accepted decision and still miss a consumer exception. A shared path can point to an owner
with no declared choices. Word matches vary by language, and automatic ranking can load a model.

## 2. Decision Drivers

- Find the same governing clauses for equivalent requests even after a search miss.
- Keep discovery local to affected choices and independent of embedding availability.
- Preserve the authority, discretion and role exceptions in `ADR-decision-context` §4.

## 3. Considered Options

- **Add a lexical flag alone.** Smallest edit, but the owner of a shared file can still hide the affected consumer.
- **Trace effects at their owners and check original clauses (selected).** More reading at a missing link,
  with one shared SDD procedure and no new registry to maintain.

## 4. Decision Outcome

We start from the effects of a change because the words of a request and the files it names can vary independently
of the choice a person settled.

- Claims of authority rest on applicable original clauses. → `CAP-DOCS-documentation-ownership#evidence-for-applicability` (MUST).
- Negative findings cover only verified scope. → `CAP-DOCS-documentation-ownership#limits-of-a-negative-finding` (MUST).
- SDD guidance leads from each affected feature to its decisions and exceptions. → `CAP-HARN-agent-guidance#discovery-by-effect` (MUST).
- Word searches in this procedure use lexical mode even after a miss. → `CAP-HARN-agent-guidance#supplementary-search` (MUST).
- SDD guidance distinguishes an unresolved effect from a completed check. → `CAP-HARN-agent-guidance#incomplete-discovery` (MUST).

## 5. Consequences

An unrelated search keeps its configured behavior. Incomplete links cost extra source reads.
The Adaptive Host retains its discretion. No additional lookup step binds it.

## 6. Confirmation

Check the shipped commands and loader calls in
`packages/devkit-development/tests/integration/bundles/test_settled_decisions_lookup.py` and
`packages/devkit-docs/tests/integration/bundles/docs/test_intent_guidance.py`.
Review the clauses and exceptions found by equivalent requests against the source decisions.
