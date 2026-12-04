---
id: FB-consolidated-traceability-dismissed
title: Traceability feedback, dismissed
summary: Code entrypoint derivation offers candidate pairs unrelated to the code a document's tasks changed.
target: docs/capabilities/traceability/
status: dismissed
created_at: 2026-12-04
aliases:
  - FB-entrypoints-derive-pairs-unrelated-boundaries
---

# [FB-consolidated-traceability-dismissed] Traceability feedback, dismissed

## FB-entrypoints-derive-pairs-unrelated-boundaries

- **Symptom**: entrypoints derive pairs every task boundary with every reconcile target
- **Response**: Normal behavior under `CAP-TRACE-code-entrypoints` (Non-Goals, §3.5, §3.7); revisit through a proposal if candidate lists keep growing
- **Reason**: The capability pairs every document with every candidate and leaves relevance to the spec-entrypoints review.
