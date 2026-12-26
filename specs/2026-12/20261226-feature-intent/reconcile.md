---
reconcile_id: REC-feature-intent
status: resolved
targets:
  - file: docs/behavior/capabilities/documents/CAP-DOCS-document-model.md
    resolution: modified
  - file: docs/behavior/capabilities/documents/CAP-DOCS-documentation-ownership.md
    resolution: modified
  - file: docs/behavior/capabilities/documents/CAP-DOCS-docs-bundle.md
    resolution: modified
  - file: docs/decisions/records/2026-12/20261226-intent-records.md
    resolution: modified
  - file: docs/reference/background/glossary.md
    resolution: modified
  - file: docs/reference/development/reference/docs.md
    resolution: modified
  - file: docs/behavior/usecases/documents/UC-find-the-right-documents.md
    resolution: waived
    rationale: "The lookup commands and their output stay the same; no step, extension or postcondition changes."
formal_docs:
  design: "none: DESIGN-choice-identity already derives <root>/intent/<stem> from the path, and choices.py is unchanged"
  domain: "none: no identity, relationship or lifecycle changes; the new term is a glossary row"
  operations: "none: the change adds no symptom, recovery action or command output"
---

# [REC-feature-intent] Reconciliation of SPEC-feature-intent

## Rule drafts

All ten drafts of `target-docs.md` are current rules, because the instruction and template that carry them ship here.

| Owner | Rules |
| --- | --- |
| `CAP-DOCS-document-model` | `CAP-DOCS-document-model#intent-record-form` |
| `CAP-DOCS-documentation-ownership` | `CAP-DOCS-documentation-ownership#settled-trade-off`, `CAP-DOCS-documentation-ownership#reasons-to-ask`, `CAP-DOCS-documentation-ownership#source-before-record`, `CAP-DOCS-documentation-ownership#missing-source`, `CAP-DOCS-documentation-ownership#sourced-statements`, `CAP-DOCS-documentation-ownership#no-repeated-confirmation`, `CAP-DOCS-documentation-ownership#kept-answer`, `CAP-DOCS-documentation-ownership#scope-in-the-question` |
| `CAP-DOCS-docs-bundle` | `CAP-DOCS-docs-bundle#intent-writing` |

`ADR-intent-records` cites these IDs instead of the drafts. Its decision is unchanged. The fact-type table and its copy in
`living-spec-writing` hold the same 16 rows. No target holds a `[planned]` rule that this change delivers.

## Differences from target-docs.md

- The table row is shorter than its draft, because `living-spec-writing` has a tested size limit.
- `intent-writing` changed after a probe of the lookup, the reader check and the review: `plan.md` names each correction.
- The instruction asks for an ADR where the proposal also allowed a work record. The rules leave the place open, so they
  need no change.

## Unaffected architecture

`docs/system/architecture/` names no direction document, and `ARCH-05-2-components` lists bundle instructions and templates
only as kinds.

## Deferred work and feedback

- `FB-direction-records-references-unchecked` stays open. It is outside the agreed scope.
- Adoption in devkit features is a non-goal of this change. `PROP-orchestration-intent` owns the delegation records.
