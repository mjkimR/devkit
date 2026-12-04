---
id: FB-sibling-padr-citation-in-parallel-planning
title: A Planning run cannot cite a PADR of a dependency proposal that is still in its own Planning
scope: repo
kind: friction
category: instruction-conflict
target: RULE-document-reference
origin: agent
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-03
---

# [FB-sibling-padr-citation-in-parallel-planning] A Planning run cannot cite a PADR of a dependency proposal that is still in its own Planning

## 1. Friction / Question (friction, question)

- **Context**: Planning a proposal whose `depends_on` names a proposal still in Planning on its own `plan-<slug>`
  branch; the dependency's PADRs define the grammar this proposal extends.
- **Expectation**: The decision should be cited by its full ID, since documents refer to ID-bearing documents by ID.
- **Actual**: A code-span citation of the dependency's PADR fails `RULE-document-reference` ("no document has the
  ID") on this branch, because the PADR exists only on the other Planning branch. The delivery-roles contract also
  forbids hiding missing IDs in prose, so writing the ID as plain text is not a clean alternative.
- **Workaround (or Interpretation Chosen)**: The citations name the dependency proposal by ID and describe its
  decisions ("the rule-ID decision of" the dependency) without the PADR IDs.
- **Suggestion**: State in the Planning reference how to cite a decision of a dependency proposal that is not on
  the base yet (cite the proposal ID plus a description), or let `RULE-document-reference` accept a PADR whose
  proposal is a listed `depends_on` with a `plan-<slug>` branch.

## Resolution

- **Disposition**: SPEC-planning-citation-guidance: a decision that exists only as a PADR of a depends_on proposal still in Planning is cited by its PROP ID plus a description until handoff (CAP-DLV-delivery-roles, planning.md); a bundle guidance test verifies it.
