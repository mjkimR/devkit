---
reconcile_id: REC-volatile-remarks-store
status: resolved
targets:
  - file: docs/capabilities/documents/CAP-DOCS-volatile-remarks.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-document-lookup.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-namespaces.md
    resolution: modified
  - file: docs/capabilities/governance/CAP-GOV-evaluation-lifecycle.md
    resolution: modified
  - file: docs/capabilities/governance/CAP-GOV-spec-rules.md
    resolution: modified
  - file: packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/id_convention/guide.md
    resolution: modified
  - file: docs/architecture/ARCH-05-2-components.md
    resolution: modified
  - file: docs/decisions/2026-12/20261209-volatile-remark-store.md
    resolution: modified
  - file: packages/devkit-docs/README.md
    resolution: modified
  - file: docs/steering/glossary.md
    resolution: waived
    rationale: "The term Volatile remark is deferred to a Host follow-up turn because a concurrent unit (SPEC-host-only-delivery-model) edits the glossary; the exact wording is item 1 of the pending follow-up in tasks.md, and no rule or check of this unit reads the term."
  - file: docs/capabilities/harness/CAP-HARN-command-mount.md
    resolution: waived
    rationale: "Its section 4.2 subcommand catalog lacks the row for devkit docs remarks add, list and renew owned by CAP-DOCS-volatile-remarks; docs/capabilities/harness/ is outside this unit's write scope, so the exact row is item 4 of the pending follow-up in tasks.md for the Host's follow-up turn. The catalog restates ownership only; no contract of the new commands depends on it."
formal_docs:
  design: "none: no design document covers the document system's file stores; the remark file format is an authored and parsed interface, so CAP-DOCS-volatile-remarks owns it (plan.md section 4)"
  domain: "none: no domain model covers documents or remarks; the meaning of a remark is the Remark admission rule and the glossary term of the follow-up"
  operations: "none: no operations document routes hygiene notices or document-system warnings; REMARK_SIGNAL and REMARK_INVALID carry their fixes"
---

# Reconcile: `SPEC-volatile-remarks-store`

## Reflection

- `CAP-DOCS-volatile-remarks` (new, `active`): the eighteen rule drafts of `target-docs.md` as current rules
  (store, commands, signals), with the refinements Development settled (safe lower-cased area directory, control
  characters, case-folded refusals, conflict-marker rule, symlinked target refusal, duplicate-ID refusal, body layout)
  and section 4 interfaces and codes. `#authored-resolution` is `[partial]`: the devkit-spec handoff and the
  `RULE-markdown-link` fix can still write a remark file; the handoff part is tracked as
  `FB-handoff-rewrites-remark-files`, while link checking of remark bodies is stated as intended. `usecases: []`
  (spec assumption 7).
- `CAP-DOCS-document-lookup`: rule `#area-remarks` appended as rule 11 of section 3.8 (after `#area-blockers`, which
  landed first), summary and scope, usage line, `AREA_SUMMARY` `remarks=`/`drifted=` after `blockers=`, `AREA_REMARK`
  lines after `AREA_BLOCKER`, JSON `summary.remarks`, `summary.drifted` and `remarks` before `notices`, and the
  `REMARK_INVALID` row in 4.5. Entrypoints unchanged: the layer lives in the already listed evidence `area` files.
- `CAP-DOCS-document-model`: **Exclusions** replaced by **Index exclusions** (`#index-exclusions`); the two contract
  markers of `test_index.py` moved to the new ID; no other citation of the old ID remained.
- `CAP-DOCS-namespaces`: scope names the per-docs-root remark stores, owned by `CAP-DOCS-volatile-remarks`.
- `CAP-GOV-evaluation-lifecycle`: the hygiene-extension examples name `docs-remarks` and `REMARK_SIGNAL`.
- `CAP-GOV-spec-rules` and the `RULE-id-convention` guide: the date- and number-based reference check excepts the
  remark stores beside materials, as `id_convention.py` skips them (reconcile-check-02).
- `ARCH-05-2-components`: the `devkit_docs.features.remarks` row with its edges and the `evidence` edge; the docs
  container label. `.devkit/architecture.toml` declares the same (feature, two edges, `evidence` edge, public modules
  `documents.services.handoff` and `remarks.usecases.area`).
- `ADR-volatile-remark-store`: reference repair only; every drafted-rule citation in its Decision Outcome now cites
  the written rule ID. `ADR-area-rollup` already carries the partial-supersession pointer line verbatim from the
  handoff; this unit did not edit it.
- `packages/devkit-docs/README.md`: the remarks feature, its commands, the area layer and the hygiene extension.

## Planned direction

The targeted documents hold no `[planned]` rule or `status: planned` document that this change delivers or touches;
`CAP-DOCS-volatile-remarks` was written directly as `active`.

## Deferred work and follow-ups

- Scrub and apply stay deferred by Planning decisions 5 and 6 until a scrub over many remarks is reported;
  `ADR-volatile-remark-store` records the follow-up. No feedback item is opened for an untriggered deferral
  (`ADR-dismiss-untriggered-feedback`).
- `FB-handoff-rewrites-remark-files`: the devkit-spec handoff skip of remark stores (denied path in this unit).
- Host follow-up turn (tasks.md pending items 1, 2 and 4): the glossary term **Volatile remark** and the
  feedback-sweep routing line, deferred while SPEC-host-only-delivery-model edits those files, and the
  `CAP-HARN-command-mount` catalog row, outside this unit's write scope.

## Source feedback

None: the proposal carried no source feedback.
