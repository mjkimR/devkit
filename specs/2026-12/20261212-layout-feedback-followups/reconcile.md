---
reconcile_id: REC-layout-feedback-followups
status: resolved
targets:
  - file: docs/capabilities/governance/CAP-GOV-spec-rules.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-proposal-planning.md
    resolution: modified
formal_docs:
  design: "none: DESIGN-proposal-handoff describes how handoff copies target_area and boundaries.owns into plan.md and tasks.md, which is unchanged; the diff changes only the rule remediation string, its guide, a docstring and capability wording"
  domain: "none: no domain term, entity, persisted format, identity derivation or ordering is introduced; boundaries.owns and _Boundary: are existing terms"
  operations: "none: no OPS runbook covers Planning boundary checks; the procedure lives in the rule guide and CAP-DLV-proposal-planning, both updated"
---

# Reconcile: `SPEC-layout-feedback-followups`

## Living Spec reflection

- `CAP-GOV-spec-rules` §3.12 (`RULE-proposal-boundaries`) gains one bullet: a path the Development will create is
  declared by its nearest existing parent; the repository root is never an entry, so a new top-level directory stays
  out of `target_area` and `boundaries.owns`, is named in the proposal text, is covered by its owned source directory
  when filled only by moves, and goes into Development's `_Boundary:` entries; a missing top-level entry still warns
  and the remediation names this form. This matches `REMEDIATION` in
  `packages/devkit-spec/src/devkit_spec/features/governance/usecases/proposal_boundaries.py` and the guide §1/§3
  (AC-02, AC-03).
- `CAP-DLV-proposal-planning` `target_area` row: the same convention in its parenthetical (review-01 finding 1,
  closed by reverify-01).
- The rule guide (bundle source, synced; `.devkit/installation.json` checksums updated) carries the full statement.
- `ProposalInPlanningError` docstring: code documentation only; `CAP-DLV-proposal-authoring` §4.4 already lists
  `new --with-target-docs` on an existing bundle among the `SPEC_PROPOSAL_IN_PLANNING` writes, so no Living Spec
  change is needed for AC-01.
- No `[planned]` rule or `status: planned` frontmatter in either target is delivered by this change.
- `ADR-proposal-acceptance` is unchanged: the convention interprets its "nearest existing parent" form where that
  parent is the repository root, with no new frontmatter key or entry marker.

## Entrypoints

`devkit spec entrypoints derive` candidates were not applied: both capabilities were touched for wording only, and
`CAP-GOV-spec-rules` already lists `packages/devkit-spec/src/devkit_spec/features/governance/` and the bundle
`rules/` directory.

## Deferred work

None: both source feedback records are addressed in full.

## Source feedback

- `FB-in-planning-error-docstring-omits-target-docs`: resolved (AC-01; docstring diff verified by review-01).
- `FB-boundaries-cannot-name-new-top-level-roots`: resolved by the documented convention (AC-02, AC-03; rule test
  `test_a_missing_top_level_directory_still_warns_and_the_remediation_names_the_convention`, review-01, reverify-01).
