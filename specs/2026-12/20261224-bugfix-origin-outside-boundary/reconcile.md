---
reconcile_id: REC-bugfix-origin-outside-boundary
status: resolved
targets:
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
    resolution: modified
  - file: docs/usecases/delivery/UC-drive-development-to-integration.md
    resolution: waived
    rationale: "Its steps name the fix and the review without listing boundary routes or loosened checks; no step, extension or postcondition changes."
formal_docs:
  design: "none: only guidance text changes; no mechanism, format or protocol is added."
  domain: "none: no term, identity or relationship changes."
  operations: "none: no command, recovery step or operator action changes."
---

# Reconciliation for `SPEC-bugfix-origin-outside-boundary`

- `CAP-DLV-delivery-workflows#fault-repaired-at-its-origin` states the three routes that stage `fix-verify` names.
  `#matching-faults-follow-scope` already states that a match outside the scope is reported.
- Both `loosened-checks-verified` rules list removed, skipped and weakened tests, as `spec-review` and the adaptive
  `reviewer` role do. The ban on weakening a test to make a check pass stays in `spec-review`.
- `ADR-bugfix-cause-before-fix` and `ADR-verify-loosened-checks` keep their decisions. Existing entrypoints cover the
  changed files.
- `docs/architecture/` states no bugfix or review procedure. No planned rule is delivered or deferred. Agent compliance
  stays review only.
