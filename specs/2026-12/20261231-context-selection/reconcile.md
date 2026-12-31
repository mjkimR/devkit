---
reconcile_id: REC-context-selection
status: resolved
targets:
  - file: docs/behavior/capabilities/distribution/CAP-DIST-working-context.md
    resolution: modified
  - file: docs/behavior/usecases/delivery/UC-route-development-intent.md
    resolution: modified
  - file: docs/system/domain/delivery/DOMAIN-delivery-relationships.md
    resolution: modified
  - file: docs/system/designs/distribution/DESIGN-working-context/design.md
    resolution: modified
  - file: docs/reference/development/reference/distribution.md
    resolution: modified
  - file: docs/reference/background/glossary.md
    resolution: modified
related_designs: [DESIGN-working-context]
related_domains: [DOMAIN-delivery-relationships]
formal_docs:
  operations: "none: The local context command has one action owner. The distribution reference covers its remedies without cross-system routing."
---

# Reconcile `SPEC-context-selection`

All six targets in `PROP-context-selection-target` reflect the approved read and retirement changes.
No planned marker in these passages covers an outstanding part of this work.

- `CAP-DIST-working-context` owns native and confirmed access, exact writes and sharing refusals.
  Retain independent-proof and recovery-preview IDs. CLI and storage tests cover AC-01 to AC-03.
- `UC-route-development-intent` extension 2r and examples cover discovery, independent evidence
  and stopping when verification fails. Development guidance tests cover both approaches for AC-04.
- `DESIGN-working-context` describes version 2, ordering, key verification, locking and hold lifetime
  against the project feature's WorkingContext.execute and ContextStore. Version 1 remains confirmed-only.
- `DOMAIN-delivery-relationships` separates assignment key, name, task and generation in the concurrent
  Host example. The glossary aligns assignment note and assignment binding with that example.
- Distribution reference examples and the error table match project/cli.py. Verify bare and confirmed
  reads in the executable example. No required setup or change to unrelated task resolution or sync.
- `FB-confirmed-context-input-burden` resolved for supported bindings by the AC-01 trials recorded in
  `PLAN-context-selection` and refusal tests. Unsupported callers keep independent recovery.
  A separate Host trial used installed development guidance and a real delegated reader after simulated
  instruction loss. Without a command or task hint, it chose bare refresh, identified its hold and next
  check, requested confirmation and took no action. This single choice test complements scripted compactions.
- Cross-assignment corrections and reminders stay with `PROP-context-corrections` and
  `PROP-context-refresh-reminder`. Neither is a prerequisite for the read.

Entrypoint derivation found six existing anchors and no missing paths. Keep the current CLI,
use case, storage and workflow anchors. The additional tests, guidance, README and helper
candidates add no independent route to these contracts. The distribution example returned
`Inspect the unstaged diff` and checked the verification reminder before the confirmed read.
