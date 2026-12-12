---
reconcile_id: REC-essential-review-p3
status: resolved
targets:
  - file: docs/capabilities/distribution/CAP-DIST-essential-bundle.md
    resolution: modified
  - file: docs/decisions/2026-12/20261212-essential-review-p3.md
    resolution: modified
formal_docs:
  design: "none: The reviewer Return and triage Output describe chat reports without a persisted format or shared mechanism."
  domain: "none: The local severity rubrics classify findings within a review without introducing an entity or identity."
  operations: "none: Routing keeps the same implementer, missing-agent handling and two-round limit."
---

# Reconciliation of `SPEC-essential-review-p3`

`CAP-DIST-essential-bundle` owns both reports. Its existing Code-reviewer role and Review triage rules retain
their names. The added rules cover evidence, ordered counts, rework, remaining choices, independent verification
and follow-up. `ADR-essential-review-p3` now cites the four delivered rules in place of draft labels.
Neither target contains planned markers. All blueprint behaviors are delivered.

## Comparison

- Design. At `664205594`, `orchestrate/roles/code-reviewer.md` reports per-round counts.
  `review-triage/SKILL.md` counts surviving findings across all sources.
  `CAP-DIST-essential-bundle#reviewer-return` and `CAP-DIST-essential-bundle#triage-summary` own those
  orderings. AC-02 and AC-04–06 check the distinction. Neither output has a storage reader.
- Domain. Both rubrics use `CAP-DIST-essential-bundle#optional-review-evidence`.
  AC-01 separates unit ambiguity from a defect and taste. `CAP-DLV-maintenance-sweep#priorities` remains
  specific to the independent sweep.
- Operations. Only Routing changed in `orchestrate/SKILL.md`. AC-02–03 check the exit and remaining caller
  decision in `CAP-DIST-essential-bundle#bounded-review-rework`. The stance and missing-agent tests still pass.
- The existing skills directory covers the two independently installed skills. Package ownership and opt-in
  selection under `ARCH-05-1-containers` are unchanged. No use case or screen changes.
