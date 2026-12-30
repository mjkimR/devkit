---
id: PLAN-passage-ranking
spec: SPEC-passage-ranking
---

# Technical Plan for `SPEC-passage-ranking`

## 1. Constitution & Invariant Review

None. Preserve `CAP-DOCS-document-search` fields, pins and scope and `CAP-SRCH-document-search` independent votes.
The experimental query union would lose per-member evidence. Use passage scores within each member instead.

## 2. Architecture Overview & Impact

Keep field extraction and scoring in the documents feature. Reuse SearchIndex for candidate eligibility,
embedding reuse and reciprocal rank fusion. An optional per-member ordering step lets existing callers keep their scores.
Extend `packages/devkit-dist/src/devkit_dist/features/search/services/index.py#SearchIndex` to boost eligible hits before voting.
No new dependencies, cross-feature edges, persisted indexes, domain concepts or operational configuration.
The passage helper is local to the document policy and needs no shared marker.

## 3. Component & Interface Design

Scoped documents → hybrid member hits → passage ordering → existing multi-query votes → pins and limit.
Use the existing search result types. No changes to CLI input, output or stored data.

## 5. Error Handling & Edge Cases

Keep the hybrid ordering without informative matches. Leave lexical fallback, explicit mode errors and empty scopes intact.

## 6. Verification & Test Plan

Use targeted document and search tests for AC-01 through AC-03. Replay the independent English queries and
eight Knowledge lookups. Inspect rank losses. Run just lint-check, type checks, just test-affected and devkit rules check.
