---
reconcile_id: REC-adaptive-steering
status: resolved
targets:
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
    resolution: modified
  - file: docs/usecases/delivery/UC-advance-an-idea.md
    resolution: modified
  - file: docs/architecture/ARCH-07-deployment.md
    resolution: modified
  - file: docs/decisions/2026-12/20261222-adaptive-steering.md
    resolution: modified
formal_docs:
  domain: "none: The task object and assignment ownership stay unchanged."
  design: "none: The steering skill uses existing projection and checkpoint prose without an extension schema change."
  operations: "none: Stop uses existing Host interruption recovery with no new operator or diagnostic."
---

# Reconciliation for `SPEC-adaptive-steering`

- `CAP-DLV-adaptive-development` owns the seven forms and their scope, the investigation criteria,
  convergence limits and mode continuity. Preserve the existing kernel selection and goal pursuit
  rule IDs. The controls narrow the Host's next action without new landing authority.
- `UC-advance-an-idea` covers informal input, correction, convergence, return and interruption.
  The entry skill and control skill share the adaptive Host references.
- `ARCH-07-deployment` includes the second projected skill from the bundle manifest.
  `ADR-adaptive-steering` links the delivered rules. The package README and installation guide show usage.
- The Host continues to validate the original task before acting. The current-context reference
  stores the mode alongside that task under the existing headings. The manifest adds a skill
  without touching `DESIGN-adaptive-extension-schema`. The stop path uses the existing recovery
  steps in the tier reference. No planned markers apply and no implementation work is deferred.
