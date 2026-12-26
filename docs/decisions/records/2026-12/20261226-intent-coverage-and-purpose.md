---
id: ADR-intent-coverage-and-purpose
title: Explain matching Intent separately from purpose
summary: For planners tracing a recurring trade-off, we select sourced passages by declared paths and follow explicit purpose links separately, to preserve every reason without extending authority, accepting validation of both declarations.
proposal: SPEC-intent-applicability-and-purpose
status: accepted
created_at: 2026-12-26
---

# [ADR-intent-coverage-and-purpose] Explain matching Intent separately from purpose

## 1. Context & Problem Statement

A feature can inherit several trade-offs and serve two goals. A single tree cannot show both
without duplication. A planner sometimes knows the feature before any file. An ordinary citation
does not say that one decision advances another.

## 2. Decision Drivers

- Account for all overlapping coverage without repeated consumer edits.
- Explain each passage from current evidence without weakening explicit adoption.
- Trace deep and shared ancestry without requiring an optional engine.

## 3. Considered Options

- Keep only explicit adoption. No new syntax, but future consumers repeat each association and
  a query cannot distinguish declared purposes from prose.
- Extend the scoped reader with independent path and purpose declarations (selected).
  One snapshot supplies the evidence. Authors must maintain patterns and parent keys.
- Also expose passage and Intent nodes to Cypher. Short joins become possible but need a second
  projection and still leave deep traversal to the reader.

## 4. Decision Outcome

Keep selection and explanation separate in the existing reader. This permits one source per
decision and preserves the limits in `ADR-human-decision-authority` §4.

- Authors can declare file coverage independently of operating mode. → `CAP-DOCS-document-model` the **Intent path declarations** draft (MAY).
- Explicit links identify broader purposes. → `CAP-DOCS-document-model` the **Declared purposes** draft (MUST).
- Purposes form a directed acyclic graph. → `CAP-DOCS-document-model` the **Purpose ancestry** draft (MUST).
- A passage retains each reason for its selection. → `CAP-DOCS-document-lookup` the **Match evidence** draft (MUST).
- Neither association extends a grant. → `CAP-DOCS-document-lookup` the **Adoption boundary** draft (MUST).
- The reader explains all reachable purposes without Cypher. → `CAP-DOCS-document-lookup` the **Purpose explanation** draft (MUST).

## 5. Consequences

An area move retains the root and stem. A source tree move requires checking the patterns.
A purpose describes the whole record. It cannot settle a sentence-level exception. Inspect
each original before applying a choice. Reconsider a graph projection if a concrete cross-document
join cannot be answered from the explained rows.

## 6. Confirmation

Exercise overlap, a sibling adoption, a shared ancestor, a cycle and a five-edge chain in
`packages/devkit-docs/tests/integration/features/documents/test_choices.py`.
Compare results with and without the optional engine. Verify unchanged `docs graph schema`.
