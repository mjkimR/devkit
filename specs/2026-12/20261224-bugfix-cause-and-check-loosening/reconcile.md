---
reconcile_id: REC-bugfix-cause-and-check-loosening
status: resolved
targets:
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
    resolution: modified
  - file: docs/decisions/2026-12/20261224-bugfix-cause-before-fix.md
    resolution: modified
  - file: docs/decisions/2026-12/20261224-verify-loosened-checks.md
    resolution: modified
  - file: docs/usecases/delivery/UC-drive-development-to-integration.md
    resolution: waived
    rationale: "Its steps name the review and its envelope without listing what a reviewer checks; no step, extension or postcondition changes."
formal_docs:
  design: "none: only guidance text changes; no mechanism, format or protocol is added."
  domain: "none: no term, identity or relationship changes."
  operations: "none: no command, recovery step or operator action changes."
---

# Reconciliation for `SPEC-bugfix-cause-and-check-loosening`

- `CAP-DLV-delivery-workflows` rules `cause-before-fix`, `fault-repaired-at-its-origin`, `refuted-changes-reverted`
  and `matching-faults-follow-scope` match **Cause before fix** in both bugfix workflows. `loosened-checks-verified`
  matches Step 3 of `spec-review` and the merge step of the lens fan-out.
- `CAP-DLV-adaptive-development#loosened-checks-verified` matches the `reviewer` role procedure.
- The existing entrypoints of both capabilities cover the changed bundle files, so none is added.
- `docs/architecture/` states no bugfix or review procedure. No planned rule is delivered or deferred.
- One before-and-after run of a small bugfix gave the same fix with either guidance. The new guidance only made the cause
  evidence and the search more explicit. Agent compliance stays review only.
