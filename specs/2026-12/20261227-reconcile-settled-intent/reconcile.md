---
reconcile_id: REC-reconcile-settled-intent
status: resolved
targets:
  - file: docs/decisions/records/2026-12/20261227-reconcile-settled-intent.md
    resolution: modified
  - file: docs/decisions/records/2026-10/20261007-dual-source-of-truth-and-periodic-reconciliation.md
    resolution: modified
  - file: docs/direction/intents/documents/documentation-drift.md
    resolution: modified
  - file: docs/behavior/capabilities/documents/CAP-DOCS-documentation-ownership.md
    resolution: modified
  - file: docs/behavior/capabilities/delivery/CAP-DLV-maintenance-sweep.md
    resolution: modified
  - file: docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md
    resolution: modified
  - file: docs/behavior/capabilities/delivery/CAP-DLV-adaptive-development.md
    resolution: modified
formal_docs:
  design: "none: The docs drift checklist changes its recommendation criteria without changing the router or report format."
  domain: "none: Findings keep the same priorities, dispositions and pending state."
  operations: "none: The sweep still reports risks and applies nothing. Recovery and approval owners are unchanged."
---

# Reconciliation for `SPEC-reconcile-settled-intent`

## Decision and scope

`ADR-reconcile-settled-intent` replaces only the repeated arbitration requirement in
`ADR-dual-source-of-truth-and-periodic-reconciliation` §4. Both partial replacements resolve.
The shared Intent record for documentation drift cites the owner's decision.
`CAP-DOCS-documentation-ownership#reconciling-drift` covers authorized corrections.
`CAP-DLV-delivery-workflows` and `CAP-DLV-adaptive-development` adopt the record in their respective modes.
The existing limits on changing commitments, reporting missing sources and handling out-of-scope work remain.

## Verification

- AC-01 and AC-02. For a settled 30-second timeout, the checklist recommends correcting a guide that says 10
  or repairing code that uses 10. The previous checklist referred both choices to the user.
  Without evidence of which timeout was intended, the question remains open even if the tests expect 10.
  The owner queries return four sections of the same Intent record in each applicable mode.
- AC-03. `CAP-DLV-maintenance-sweep#drift-recommendations` points to
  `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/code-sweep/references/docs-drift.md` §4.
  The sweep test checks both recommendations, unresolved intent, independent risk limits and no application.
  `UC-run-a-maintenance-sweep` steps 3–5 already leave disposition to the developer.
  The router and run protocol still govern priorities, unanswered findings and report contents.

No planned rule or planned document in these targets became current. The references to planned markers describe
existing handling. The checklist changes no package boundary or entry mechanism in `ARCH-05-2-components`.
The sweep router remains the capability entrypoint. The checklist belongs to its specific rule.
Tests and the checklist supply no additional entrypoints for the other capabilities.
