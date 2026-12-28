---
id: ADR-adr-material-locations
title: File decisions with direction and research with reference
summary: For contributors looking for a decision or an independent study, we group ADRs with direction and research with reference to keep filing independent of who cites a study, accepting separate browsing paths for a decision and its evidence.
proposal: SPEC-adr-material-locations
supersedes: [ADR-purpose-grouped-docs]
status: accepted
created_at: 2026-12-28
---

# [ADR-adr-material-locations] File decisions with direction and research with reference

## 1. Context & Problem Statement

A single benchmark can serve several proposals or remain useful without any decision.
Authors need a predictable location before they know which choices the study will inform.

## 2. Decision Drivers

- Keep the purpose and kind levels consistent across document roots.
- Let agents find research independently of decision status or adoption.

## 3. Considered Options

- Keep a decisions group. A study appears tied to a choice even if it has no consumers.
- Move only materials. The remaining group adds a directory for one kind.
- Split by purpose (selected). Readers follow references between choices and evidence.

## 4. Decision Outcome

- ADRs sit under direction and materials under reference, retaining each kind's identity and dated layout.
  → `CAP-DOCS-document-model#purpose-groups` (MUST).

Supersedes in part `ADR-purpose-grouped-docs`: the assignment of decision records and materials to one purpose group.

## 5. Consequences

The five groups keep two levels. A superseded decision keeps its location and status.
A live proposal keeps its local files until handoff. Existing evidence links in completed work need resolution.

## 6. Confirmation

Check the seeded tree, proposal handoff and historical evidence tests against the document model.
