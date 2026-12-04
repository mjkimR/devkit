---
reconcile_id: REC-planned-rule-markers
status: resolved
targets:
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-document-lookup.md
    resolution: modified
  - file: docs/capabilities/governance/CAP-GOV-spec-rules.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-proposal-planning.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-delivery-roles.md
    resolution: modified
  - file: docs/capabilities/collaboration/CAP-COLL-shared-artifacts.md
    resolution: modified
  - file: docs/capabilities/collaboration/CAP-COLL-work-scope-registry.md
    resolution: modified
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-in-repo-bundles.md
    resolution: modified
  - file: docs/usecases/governance/UC-keep-the-living-spec-consistent.md
    resolution: modified
  - file: docs/usecases/delivery/UC-plan-and-hand-off-a-proposal.md
    resolution: modified
  - file: docs/architecture/ARCH-04-1-ecosystem-boundaries.md
    resolution: modified
formal_docs:
  design: "none: DESIGN-proposal-handoff copies target-docs.md and rewrites body references through the existing ID rewrite, which now sees marker references with no change of its own; no other DESIGN describes rule parsing, worker inspection scope or hygiene extensions"
  domain: "none: no DOMAIN document defines capability rules, markers or rule hygiene; the delivery and distribution domain documents are unaffected"
  operations: "none: no OPS document routes rule hygiene, and the new advisories are NOTICE level and never fail a run"
---

# Reconciliation: `SPEC-planned-rule-markers`

## Contract comparison

The targets follow `PROP-planned-rule-markers-target` sections 1 and 2 and the diff `6147e6683..HEAD`; the decisions
are `ADR-rule-markers` and `ADR-planned-direction-placement`.

- `CAP-DOCS-document-model`: Scope names the markers; section 3.3 rule 8 **Marker references** (the work ID as a body
  reference flagged `marker: planned`, rule 4 unchanged); section 3.6 rules 8 **Rule markers** (grammar, positions,
  keywords, one marker, slug unchanged), 9 **Marker lookalikes** and 10 **Marker record** (`marker`, `work`,
  `malformed`); 3.4 rule 3 states memo format version 3; 4.2 lists the reference `marker`; 4.4 lists the new `Rule`
  fields and `Reference.marker`. Code: `models/rules.py`, `models/model.py`, `models/parse.py`,
  `repositories/memo.py`; tests `test_rule_markers.py`, `test_rule_lookup.py`, `test_proposal_handoff.py`.
- `CAP-DOCS-document-lookup`: the `refs` JSON reference keys gain `marker`; `resolve` JSON is unchanged (left to
  `PROP-rule-status-lookup`).
- `CAP-GOV-spec-rules`: section 3.3 gains the marker-reference exemption; new section 3.18 **Planned rule hygiene**
  with rules **Marker references never block**, **Planned rule notices** (the three `NOTICE` codes, message and
  `[TARGET]`), **Open work is silent** and **Never blocking**; 4.3 Packaging names the planned-rule hygiene. Code:
  `document_reference.py`, `hygiene.py`, `base/errors.py`, `pyproject.toml` entry point `spec-planned-rules`; the
  rule guide states the exemption.
- `CAP-DLV-proposal-planning`: new rule 17 **Planning writes planned rules**; rule 13's decomposition return restores
  the `targets` capability files to the merge base; the 4.1 layout line, the `target-docs.md` recommendation and the
  4.4 `targets` and body description describe the reduced blueprint and the scaffold of `scaffold.py`. Rule 9 is not
  touched.
- `CAP-DLV-delivery-roles`: the `planning-worker` write row and the 4.2 Scope bullet (`planned-rules` source) match
  `inputs.derive_scope` and its test.
- Ad-hoc wording inventory: `CAP-COLL-shared-artifacts` drops the follow-up clause, `CAP-COLL-work-scope-registry`
  states the current limit, `CAP-HARN-agent-guidance` deletes the "direction only" sentence and rewrites the
  spec-pointer sentence as the blueprint says, `CAP-DIST-in-repo-bundles` deletes §7 Open Items.
- `UC-keep-the-living-spec-consistent`: the goal's closing clause now names accepted direction marked on rules (the
  blueprint calls it the postcondition; the sentence sits in the goal). No step changes.
- `UC-plan-and-hand-off-a-proposal`: step 3 names the planned rules Planning writes and lists in `targets`
  (rule 17); extension 2d restores those capability files before the decomposition return (rule 13). The blueprint
  said no other use case changes; reconcile-check-01 found this one restates both rules.
- `ARCH-04-1-ecosystem-boundaries`: the Planning Worker row allows its proposal's planned rules in the `targets`
  capability documents and restricts writes outside them, as `CAP-DLV-delivery-roles` states.
- `CAP-GOV-spec-rules` names `spec-rejected-proposals` as the extension holding the milestone checks, now that
  devkit-spec registers two; `CAP-HARN-agent-guidance` routing rows add the planned-rule trigger of
  `living-spec-writing` and `capability-writing`.
- Guidance (bundle sources, not Living Spec targets): blueprint §5 items 1-13 are applied in the docs and spec
  bundles; `devkit sync` updated `.devkit/installation.json`.

## Deviations

- `CAP-DIST-in-repo-bundles`: the blueprint asks to renumber §8 after deleting §7, but `ADR-adaptive-dev-distribution`
  cites "`CAP-DIST-in-repo-bundles` §8" and `docs/decisions/` was outside the write scope, so the heading keeps the
  number 8. One-off exception; `FB-in-repo-bundles-section-number-cited-by-adr` carries the renumbering.
- `CAP-HARN-agent-guidance`: the spec-pointer paragraph already described wording the `spec-pointer` fragment no
  longer carries; only the blueprint sentence changed, and `FB-agent-guidance-spec-pointer-statement-drift` records
  the drift.

## Planned rules, deferred work and source feedback

- No capability rule carries a marker on this branch or the base, so there are no planned rules to deliver or remove
  (`devkit docs refs SPEC-planned-rule-markers --direction in` lists none).
- Deferred to the dependent proposals, unchanged: `marker` and `work` in `devkit docs resolve` JSON and status
  computation (`PROP-rule-status-lookup`), reconcile rule evidence (`PROP-reconcile-rule-evidence`).
- No Source feedback section in `spec.md`; the unit's feedback files stay open for the sweep.

## Entrypoints

The changed code lies under existing entrypoints of `CAP-DOCS-document-model` (`features/documents/`) and
`CAP-GOV-spec-rules` (both governance feature directories and `hygiene.py`), which `devkit spec entrypoints derive`
reports as `declared`. Its `new` candidates are the cross product of every task boundary with every target (bundle
roots, test trees, `pyproject.toml`, broad feature directories) and none is a doorway file of the document it would
join, so no entrypoint was added.
