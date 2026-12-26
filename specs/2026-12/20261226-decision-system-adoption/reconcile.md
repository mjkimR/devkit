---
reconcile_id: REC-decision-system-adoption
status: resolved
targets:
  - file: docs/behavior/capabilities/delivery/CAP-DLV-backlog-and-milestones.md
    resolution: modified
  - file: docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md
    resolution: modified
  - file: docs/behavior/capabilities/harness/CAP-HARN-shared-code.md
    resolution: modified
  - file: docs/behavior/usecases/delivery/UC-plan-and-hand-off-a-proposal.md
    resolution: modified
  - file: docs/decisions/records/2026-11/20261102-delivery-classification.md
    resolution: modified
  - file: docs/decisions/records/2026-12/20261226-request-ownership-cases.md
    resolution: modified
  - file: docs/direction/invariants/delivery/INV-request-ownership.md
    resolution: modified
  - file: docs/system/domain/delivery/DOMAIN-feedback-lifecycle.md
    resolution: modified
related_domains: [DOMAIN-feedback-lifecycle]
formal_docs:
  design: "none: the diff changes no format, identity or mechanism that a design describes"
  operations: "none: no service, command or recovery path changes"
---

# Reconciliation: `SPEC-decision-system-adoption`

## Reflection

- `CAP-DLV-project-policy` is the only owner of what a recording does with a matched status. `DOMAIN-feedback-lifecycle` and
  `CAP-DLV-delivery-workflows` cite it. The domain document keeps what each status means.
- `CAP-HARN-shared-code#move-escalation` and the ordering paragraph of `CAP-DLV-backlog-and-milestones` apply a decision of the user
  in force before they ask.
- `INV-request-ownership#session-reclassification` reads the draft status on the plan branch. The model ran again: 54 of 54.
  `ADR-delivery-classification` and `ADR-request-ownership-cases` name both replaced conditions.
- `UC-plan-and-hand-off-a-proposal` names the confirmed reclassification as the second exception.
- Architecture is unaffected. `FB-capability-only-rule-reviews-outside-docs` is resolved here.
- No `[planned]` rule and no `status: planned` document stands in the targets for this change.
