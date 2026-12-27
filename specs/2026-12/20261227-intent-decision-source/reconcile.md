---
reconcile_id: REC-intent-decision-source
status: resolved
targets:
  - file: docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md
    resolution: modified
  - file: docs/behavior/capabilities/delivery/CAP-DLV-proposal-planning.md
    resolution: modified
  - file: docs/behavior/capabilities/documents/CAP-DOCS-document-model.md
    resolution: modified
  - file: docs/behavior/capabilities/documents/CAP-DOCS-documentation-ownership.md
    resolution: modified
  - file: docs/behavior/usecases/delivery/UC-handle-delivery-problems-and-exceptions.md
    resolution: modified
  - file: docs/behavior/usecases/delivery/UC-plan-and-hand-off-a-proposal.md
    resolution: modified
  - file: docs/behavior/usecases/delivery/UC-resolve-stale-activity-branches.md
    resolution: modified
  - file: docs/behavior/usecases/delivery/UC-route-development-intent.md
    resolution: modified
  - file: docs/decisions/records/2026-12/20261226-decision-context.md
    resolution: modified
  - file: docs/decisions/records/2026-12/20261226-intent-records.md
    resolution: modified
  - file: docs/decisions/records/2026-12/20261227-intent-decision-source.md
    resolution: modified
  - file: docs/decisions/records/README.md
    resolution: modified
  - file: docs/direction/intents/documents/recurring-decisions.md
    resolution: modified
  - file: docs/reference/background/glossary.md
    resolution: modified
  - file: docs/reference/development/reference/docs.md
    resolution: modified
formal_docs:
  design: "none: Plain Basis and copied target-docs drafts reuse the existing choices and handoff formats unchanged."
  domain: "none: One answer may require fewer records. Proposal and spec identities, relationships and states stay the same."
  operations: "none: Draft recovery retains decisions with the existing authorized revert. No new command, signal or operator."
---

# Reconciliation for `SPEC-intent-decision-source`

## Authoring and lookup

- AC-01 and AC-02. `CAP-DOCS-documentation-ownership` and `CAP-DOCS-document-model` distinguish
  the original choice from a sourced summary. The docs bundle instructions, templates, seed, glossary and
  reference use plain Basis. The decision at `global/intent/recurring-decisions` names the project owner,
  the reason for keeping answers usable and what was left unstated. The documentation owner adopts it.
  In each of SDD and Adaptive, `devkit docs choices` returned four active passages for this original and four
  for the existing ADR-backed record, with no notices. The settled decisions guidance retains checks for
  conflicts, missing evidence and changes under `ADR-human-decision-authority`.
- AC-04. `ADR-intent-decision-source` replaces only the source and recording duties it names in
  `ADR-intent-records` and `ADR-decision-context`. Both retain reciprocal pointers and accepted status.
  The ledger README and authoring guidance keep the existing change process. The writing tests check the
  terminal rule trace and older keyword form. The new ADR's five traces each resolve to one target.
  Capability, invariant and architecture rules retain their strength.

## Delivery and retention

- AC-03. `CAP-DLV-delivery-workflows` and `CAP-DLV-proposal-planning` cover one recorder, an Intent draft
  carried in `target-docs.md` and independent permission to publish. The proposal handoff test carries an answer
  without a PADR. `UC-plan-and-hand-off-a-proposal` covers rejection and preserving decisions on authorized
  draft restoration. `UC-handle-delivery-problems-and-exceptions` and `UC-resolve-stale-activity-branches`
  keep the answer before branch disposal, including direct specs, sessions and remote-only branches.
  The branch instructions and settled decisions test preserve known answers within existing authority.
  `UC-route-development-intent` includes the separate session commit.
  The development guidance and tests cover these paths, spec reconciliation and Adaptive retention.
- The application of this decision needs no deferred work, source feedback disposition or planned marker change.
  No files were removed. The glossary data and distribution reference linked from the support files exist.

## Mechanisms and entrypoints

`DESIGN-choice-identity` still describes the existing text selection and key derivation.
`DESIGN-proposal-handoff` already copies the draft independently of PADR promotion.
`DOMAIN-delivery-relationships` retains the same delivery entities. The changed proposal rejection
guidance protects the answer during recovery without changing the operator's authority, a runtime
failure code or an operations procedure. The release obligations of `ARCH-07-deployment` still apply.

Use the specific authoring and delivery instruction entrypoints in the two owner contracts.
Whole bundle roots and tests span unrelated concerns or provide evidence only.
