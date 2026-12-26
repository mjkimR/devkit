---
reconcile_id: REC-invariant-documents
status: resolved
targets:
  - file: docs/decisions/records/2026-11/20261102-delivery-classification.md
    resolution: modified
  - file: docs/reference/development/reference/viewer.md
    resolution: modified
  - file: docs/behavior/usecases/viewer/UC-read-formal-document.md
    resolution: modified
  - file: docs/behavior/ux/viewer/UX-formal-document-relations.md
    resolution: modified
  - file: docs/system/architecture/ARCH-04-delivery-strategy.md
    resolution: modified
  - file: docs/README.md
    resolution: modified
  - file: docs/behavior/capabilities/delivery/CAP-DLV-adaptive-development.md
    resolution: modified
  - file: docs/behavior/capabilities/delivery/CAP-DLV-backlog-and-milestones.md
    resolution: modified
  - file: docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md
    resolution: modified
  - file: docs/behavior/capabilities/delivery/CAP-DLV-proposal-authoring.md
    resolution: modified
  - file: docs/behavior/capabilities/delivery/CAP-DLV-proposal-handoff.md
    resolution: modified
  - file: docs/behavior/capabilities/delivery/CAP-DLV-proposal-planning.md
    resolution: modified
  - file: docs/behavior/capabilities/documents/CAP-DOCS-contract-evidence.md
    resolution: modified
  - file: docs/behavior/capabilities/documents/CAP-DOCS-docs-bundle.md
    resolution: modified
  - file: docs/behavior/capabilities/documents/CAP-DOCS-document-lookup.md
    resolution: modified
  - file: docs/behavior/capabilities/documents/CAP-DOCS-document-model.md
    resolution: modified
  - file: docs/behavior/capabilities/documents/CAP-DOCS-documentation-ownership.md
    resolution: modified
  - file: docs/behavior/capabilities/documents/CAP-DOCS-invariant-models.md
    resolution: modified
  - file: docs/behavior/capabilities/documents/CAP-DOCS-namespaces.md
    resolution: modified
  - file: docs/behavior/capabilities/governance/CAP-GOV-spec-rules.md
    resolution: modified
  - file: docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md
    resolution: modified
  - file: docs/behavior/capabilities/traceability/CAP-TRACE-code-entrypoints.md
    resolution: modified
  - file: docs/behavior/capabilities/viewer/CAP-VIEW-repository-viewer.md
    resolution: modified
  - file: docs/behavior/usecases/delivery/UC-advance-an-idea.md
    resolution: modified
  - file: docs/behavior/usecases/delivery/UC-plan-and-hand-off-a-proposal.md
    resolution: modified
  - file: docs/behavior/usecases/delivery/UC-route-development-intent.md
    resolution: modified
  - file: docs/behavior/usecases/documents/UC-find-the-right-documents.md
    resolution: modified
  - file: docs/behavior/usecases/governance/UC-keep-the-living-spec-consistent.md
    resolution: modified
  - file: docs/decisions/records/2026-12/20261222-shared-request-ownership.md
    resolution: modified
  - file: docs/decisions/records/2026-12/20261226-invariant-documents.md
    resolution: modified
  - file: docs/decisions/records/2026-12/20261226-invariant-models.md
    resolution: modified
  - file: docs/decisions/records/2026-12/20261226-request-ownership-cases.md
    resolution: modified
  - file: docs/direction/invariants/delivery/INV-request-ownership.md
    resolution: modified
  - file: docs/reference/background/glossary.md
    resolution: modified
  - file: docs/reference/development/ci-cd.md
    resolution: modified
  - file: docs/reference/development/reference/adaptive.md
    resolution: modified
  - file: docs/reference/development/reference/docs.md
    resolution: modified
  - file: docs/reference/development/reference/spec.md
    resolution: modified
  - file: docs/reference/development/setup.md
    resolution: modified
  - file: docs/system/architecture/ARCH-04-1-ecosystem-boundaries.md
    resolution: modified
  - file: docs/system/architecture/ARCH-05-2-components.md
    resolution: modified
  - file: docs/system/designs/delivery/DESIGN-proposal-handoff/design.md
    resolution: modified
  - file: docs/system/designs/documents/DESIGN-choice-identity/design.md
    resolution: modified
  - file: docs/system/designs/documents/DESIGN-invariant-model-record/design.md
    resolution: modified
  - file: docs/system/domain/delivery/DOMAIN-delivery-relationships.md
    resolution: modified
  - file: docs/system/domain/delivery/DOMAIN-feedback-lifecycle.md
    resolution: modified
  - file: docs/direction/invariants/delivery/INV-request-ownership/model/Decisions.tla
    resolution: modified
  - file: docs/direction/invariants/delivery/INV-request-ownership/model/Ownership.tla
    resolution: modified
  - file: docs/direction/invariants/delivery/INV-request-ownership/model/model.toml
    resolution: modified
  - file: docs/direction/invariants/delivery/INV-request-ownership/model/record.json
    resolution: modified
  - file: docs/decisions/records/2026-12/20261203-capability-rule-ids.md
    resolution: waived
    rationale: "The handoff wrote the pointer to ADR-invariant-documents and the replaced clauses; no citation in the record changed."
  - file: docs/decisions/records/2026-12/20261203-rule-references.md
    resolution: waived
    rationale: "The handoff wrote the pointer to ADR-invariant-documents and the replaced clauses; no citation in the record changed."
  - file: docs/decisions/records/2026-12/20261207-docs-root-archive-placement.md
    resolution: waived
    rationale: "The handoff wrote the pointer to ADR-invariant-documents and the replaced clauses; no citation in the record changed."
  - file: docs/decisions/records/2026-12/20261207-living-spec-lifecycle-status.md
    resolution: waived
    rationale: "The handoff wrote the pointer to ADR-invariant-documents and the replaced clauses; no citation in the record changed."
related_designs: [DESIGN-proposal-handoff, DESIGN-choice-identity, DESIGN-invariant-model-record]
related_domains: [DOMAIN-delivery-relationships, DOMAIN-feedback-lifecycle]
formal_docs:
  operations: "none: the command names its setup in its error texts and no diagnosis spans several owners, as section 6 of the blueprint assessed"
---
# Reconciliation: `SPEC-invariant-documents`

## Reflection

- Every rule draft of `PROP-invariant-documents-target` is a current rule. A draft that replaces a rule took the replaced rule's
  name, so its ID stays: **Rule-bearing kinds** is `CAP-DOCS-document-model#rule-population`, and so on. New rules keep their
  draft names. The three ADRs of this Unit cite the written rules.
- One draft was wrong. **Archive directories of the kinds** and **Archive placement of a kind** named directories without their
  purpose groups, which the base has. The written rules keep the groups and add `direction/invariants`.
- `INV-request-ownership` is active with 67 rules. Its text is the settled draft with one addition from the base:
  `INV-request-ownership#returned-is-inactive` says that a returned attempt's own prerequisites are no longer live, which
  `CAP-DOCS-document-model` said before.
- `CAP-DOCS-invariant-models` and `DESIGN-invariant-model-record` are new. No `[planned]` rule and no `status: planned` document
  remains for this change.
- Architecture: `ARCH-05-2-components` has the feature and its edges, `ARCH-04-1-ecosystem-boundaries` the boundary of the checker.
- Entrypoints: `CAP-DOCS-invariant-models` and `DESIGN-invariant-model-record` name theirs. No doorway of another document moved.
- `FB-invariant-documents-drops-lasting-answer` is resolved: the delivered session rule keeps both sentences.

## Moved rules

The old rule IDs are gone without an alias. Their citations in current documents and accepted ADRs name the new owner.

| Old ID | New rules of `INV-request-ownership` |
| --- | --- |
| CAP-DLV-adaptive-development#durable-outcome | `INV-request-ownership#retained-outcome` |
| CAP-DLV-backlog-and-milestones#deferred-request | `INV-request-ownership#capture` |
| CAP-DLV-backlog-and-milestones#retirement-safety | `INV-request-ownership#last-valid-owner` |
| CAP-DLV-backlog-and-milestones#single-pickup | `INV-request-ownership#single-publication`, `INV-request-ownership#provisional-candidate` |
| CAP-DLV-backlog-and-milestones#stale-requests | `INV-request-ownership#no-expiry` |
| CAP-DLV-delivery-workflows#neutral-pickup | `INV-request-ownership#fresh-task`, `INV-request-ownership#original-task`, `INV-request-ownership#reading-claims-nothing`, `INV-request-ownership#protected-records` |
| CAP-DLV-proposal-authoring#formal-adoption | `INV-request-ownership#sdd-pickup`, `INV-request-ownership#refused-sdd-pickup` |
| CAP-DLV-proposal-authoring#neutral-protection | `INV-request-ownership#protected-records` |
| CAP-DLV-proposal-handoff#adaptive-transfer | `INV-request-ownership#adaptive-pickup` |
| CAP-DLV-proposal-handoff#return-to-queue | `INV-request-ownership#explicit-return`, `INV-request-ownership#one-successor` |
| CAP-DLV-proposal-handoff#live-prerequisites | `INV-request-ownership#projected-graph`, `INV-request-ownership#incoming-prerequisites`, `INV-request-ownership#explicit-waiver`, `INV-request-ownership#last-valid-owner` |
| CAP-DLV-proposal-handoff#retry-identity | `INV-request-ownership#retry-reuses`, `INV-request-ownership#competing-claim`, `INV-request-ownership#unknown-outcome` |
| CAP-DLV-proposal-handoff#outgoing-prerequisites | `INV-request-ownership#outgoing-prerequisites` |
| CAP-DLV-proposal-handoff#retained-attempts | `INV-request-ownership#unchanged-history`, `INV-request-ownership#reserved-identities` |

## Formal responsibilities

- Design: `DESIGN-proposal-handoff` cites the rules it restated and gains the format of the `Request-Change` trailer.
  `DESIGN-choice-identity` states that a followed document without a choice adds nothing.
- Domain: `DOMAIN-delivery-relationships` and `DOMAIN-feedback-lifecycle` keep meanings and cite the document for the allowed
  changes. The other sentences on allowed changes in `DOMAIN-feedback-lifecycle` belong to subjects that have not moved.
- Removed material: the draft MAT-request-ownership-rules became the document, and its `request-ownership-model/` became
  `INV-request-ownership/model/`. The other materials stay as written.

## Deferred work

- `FB-session-work-for-a-claimed-draft` is resolved: the confirmation of a session reclassification covers the plan branch of a claimed draft.
- `FB-reader-misses-history-of-a-conflict`, `FB-capability-only-rule-reviews-outside-docs`: follow-ups outside this scope.
