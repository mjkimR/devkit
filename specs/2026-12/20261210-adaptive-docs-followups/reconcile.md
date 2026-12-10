---
reconcile_id: REC-adaptive-docs-followups
status: resolved
targets:
  - file: docs/capabilities/documents/CAP-DOCS-documentation-ownership.md
    resolution: modified
formal_docs:
  design: "none: the change moves guidance sentences between bundle instructions and references and edits test support; it adds no mechanism, persisted format or identity derivation"
  domain: "none: no concept, identity or lifecycle changes; support ownership and retirement keep their meaning in CAP-DOCS-documentation-ownership and CAP-DOCS-document-model"
  operations: "none: no symptom, evidence or recovery action changes; guidance text and tests only"
---

# Reconciliation: `SPEC-adaptive-docs-followups`

## Living Spec changes

- `CAP-DOCS-documentation-ownership#maintenance` (rule 4): adds, as `SHOULD`, that a support artifact is regenerated
  only when its actual source changed, that a support file's other users are inspected before it moves or is
  removed with every retained artifact under one live or retired canonical parent or in historical materials with
  its provenance, and that retiring a design, domain or operations document keeps its source provenance and writes
  removed source coordinates only in explicitly historical prose with the source commit. The rule's entrypoint,
  `living-spec-writing`, now states these in shared steps 4 and 5 (AC-01). No existing `MUST` changes.

## Checked without change

- `CAP-DLV-adaptive-development#current-state-documents` (rule 31): its formal-maintenance paragraph delegates to the
  shared core policy (`CAP-DOCS-document-model`, `CAP-DOCS-documentation-ownership`) and requires
  source/detail/artifact verification; the adaptive reference now reaches the three facts through its
  `living-spec-writing` pointer (AC-02), so the rule holds as written.
- `CAP-DLV-adaptive-development#planned-direction-upkeep` (rule 45): unchanged by the user's decision; it keeps
  "delete or retire" as `ADR-adaptive-doc-first-direction` clause 4 decides.
- `CAP-DLV-proposal-planning#formal-responsibility-impact`: the spec `spec-sync` formal-documents reference keeps
  its rename, split, reclassify and retire procedures and points at `living-spec-writing` for the three facts
  (AC-03); the rule names no statement that moved.
- `CAP-DOCS-document-model` archive rules: retirement placement and moves are unchanged.
- Entrypoints: none applied. `CAP-DOCS-documentation-ownership` already lists `living-spec-writing.md`; the eight
  other derived candidates are approach-bundle references, test support and tests, which are not doorways of a
  docs-ownership capability.

## Source feedback

- `FB-retirement-pointer-decision-reading`: resolved, confirmed as is by the user's decision; no ADR change.
- `FB-support-provenance-facts-lack-docs-owner`: resolved by AC-01 to AC-03; verified by the docs, adaptive and spec
  guidance tests.
- `FB-formal-lifecycle-harness-pins-adaptive-wording`: resolved by AC-04; verified by both formal lifecycle e2e
  modules.
