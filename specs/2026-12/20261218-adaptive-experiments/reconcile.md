---
reconcile_id: REC-adaptive-experiments
status: resolved
targets:
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
    resolution: modified
  - file: docs/usecases/delivery/UC-advance-an-idea.md
    resolution: modified
  - file: docs/decisions/2026-12/20261218-adaptive-trial-evidence.md
    resolution: modified
formal_docs:
  design: "none: The skill reference at 96439bc25 changes agent decisions without a shared algorithm, format or new command."
  domain: "none: The same Host evaluates the same agreed outcome within existing authority and trial bounds."
  operations: "none: The retained command and recovery facts use existing verification and resume paths."
---

# Reconciliation for `SPEC-adaptive-experiments`

The deployed evidence reference at 96439bc25 implements the ten decisions in
`ADR-adaptive-trial-evidence`. Only its draft citations changed.
`CAP-DLV-adaptive-development#comparable-gains` now accounts for skipped required work and displaced costs.
The nine other rules in `PROP-adaptive-experiments-target` follow the existing goal pursuit rules.
`UC-advance-an-idea` keeps step 4 for next actions, adds 5e for an uncertain method and checks the
retained version at step 6. A failing retained result still follows 6a.
There were no planned markers to activate, waived targets, source feedback or deferred deliverables.

- Design. Investigation and comparison stay in the existing skill reference. The selection and tie
  guarantees belong to `CAP-DLV-adaptive-development#candidate-selection`. E1–E3b check the choice
  and the version actually run. Existing entrypoints already own the reference in both documents.
- Domain. `CAP-DLV-adaptive-development#iteration-scope` still fixes the goal and constraints.
  E1 rejects the lost match. No package or feature boundary changes.
- Operations. `CAP-DLV-adaptive-development#useful-recovery-facts` and
  `CAP-DLV-adaptive-development#truthful-verification` still own recovery and reporting.
  E4–E5 exercise a retry condition and a verification gap. No new checkpoint or actor.
