---
id: ADR-intent-records
title: Record a settled trade-off once and act on it
summary: For trade-offs that return across features, we keep a person's decision in an Intent record that agents draft from sourced decisions and act on, to ask people once, accepting one more document to keep in step.
proposal: SPEC-feature-intent
status: accepted
created_at: 2026-12-26
---

# [ADR-intent-records] Record a settled trade-off once and act on it

Superseded in part by `ADR-intent-decision-source`: the §4 source requirement insofar as it requires a separate original for a new explicit recurring answer or treats illustrative examples as human decisions.

## 1. Context & Problem Statement

A person's priority and the cost they accept stand in the consequences of an ADR, while the lookup at the point of choice
returns capability rules. An agent that meets a case the rules do not name has to reconstruct the priority or ask again.
An answer given in a conversation is lost with it. `ADR-human-decision-authority` settles who may change a commitment and
leaves open how a settled one is applied and kept.

## 2. Decision Drivers

- A person settles a recurring trade-off once.
- An agent's inference never passes as a human decision.
- Each statement keeps one owner.
- Little to maintain, and easy to withdraw.

## 3. Considered Options

- **Links and ADRs alone**: nothing new to maintain, but the priority stays away from the choice, and nothing tells an
  agent to proceed or to keep an answer.
- **A section in each capability**: close to the rule, but a trade-off shared by several features gets several owners.
- **An ID-free Intent record in the reserved directory** (selected): one owner that the lookup already reads, but one more
  document that has to follow its ADR.
- **An indexed document kind with an ID**: references are checked, but it adds an ID scheme and a kind to every reader.
- **A person writes or confirms each record**: the clearest authority, but it asks people again for what they decided.

## 4. Decision Outcome

We keep a settled recurring trade-off in an Intent record, because the lookup finds it where the choice comes up and a
person need not repeat it.

- The record states situation, priority, open choices, when to ask and examples. →
  `CAP-DOCS-document-model#intent-record-form` (MUST)
- Agents act on it without asking for the same decision again. →
  `CAP-DOCS-documentation-ownership#settled-trade-off` (MUST)
- They ask about it only for a change to the commitment, an unresolved conflict or an uncovered choice beyond their
  discretion. → `CAP-DOCS-documentation-ownership#reasons-to-ask` (MUST)
- The human decision wins over a record that differs from it. →
  `CAP-DOCS-documentation-ownership#source-before-record` (MUST)
- A missing source changes neither the current rules nor the commitment. →
  `CAP-DOCS-documentation-ownership#missing-source` (MUST)
- Every statement of a record comes from a named human decision. An inference and a choice that only a gate policy
  accepted stay out. →
  `CAP-DOCS-documentation-ownership#sourced-statements` (MUST)
- A fully sourced record needs no confirmation. →
  `CAP-DOCS-documentation-ownership#no-repeated-confirmation` (MAY)
- An answer for later cases is recorded before the task ends. →
  `CAP-DOCS-documentation-ownership#kept-answer` (MUST)
- A question names the cases that each option covers. →
  `CAP-DOCS-documentation-ownership#scope-in-the-question` (SHOULD)
- The docs bundle ships the instruction and template. → `CAP-DOCS-docs-bundle#intent-writing` (MUST)

## 5. Consequences

- **Positive**: People confirm only new priorities, costs and freedoms. Agents get one place to look before they ask.
- **Negative / Risks**: An agent can misread an ADR and record it without a question. The named source
  and the priority quoted in the report are the safeguards. A record can fall behind its ADR, because only the ID in its
  declaration is checked.
- **Follow-up**: If a record is found to state an unsourced priority, reconsider confirmation for new records.

## 6. Confirmation

A bundle test checks that the instruction and template ship and that `devkit docs choices` reads a record made from the
template. Review only: whether a record says what its source says, and whether an agent asks needlessly.
