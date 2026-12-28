---
id: PLAN-adr-material-locations
spec: SPEC-adr-material-locations
---

# Technical plan for `SPEC-adr-material-locations`

## 1. Constitution & Invariant Review

Read `ADR-purpose-grouped-docs` §4 and `CAP-DOCS-document-model#purpose-groups` for AC-01.
Supersede only the assignment of the two kinds. Keep dated suffixes and ownership.
For AC-02 retain the promotion and collision rules of `CAP-DLV-proposal-handoff` §3 and
the historical link scope of `CAP-VIEW-repository-viewer`. No external rollout.

## 2. Architecture Overview & Impact

US-1 uses the shared distribution layout, docs readers, rule checks and seed.
US-2 uses development writers, catalog guidance and viewer evidence lookup.
No dependency, domain meaning, operations recovery sequence or design mechanism changes.

## 4. Storage & State Management

Move devkit's existing files once, retaining support files. Keep completed work intact.

## 6. Verification & Test Plan

Check AC-01 with seed, namespace and ID tests and compare the moved tree.
Check AC-02 with handoff tests, viewer checks and historical link validation.
Run just lint-check, just check and just test-affected against the implementation.
