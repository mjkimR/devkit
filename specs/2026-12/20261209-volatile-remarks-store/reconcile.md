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
    resolution: modified
  - file: docs/capabilities/harness/CAP-HARN-command-mount.md
    resolution: modified
  - file: packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-feedback/references/sweep.md
    resolution: modified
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
- Glossary (`docs/steering/glossary.md`): the term **Volatile remark** in section 2, owned by
  `CAP-DOCS-volatile-remarks` (Host follow-up turn).
- `CAP-HARN-command-mount`: the section 4.2 catalog row for `devkit docs remarks add|list|renew` (Host follow-up turn).
- `spec-feedback` sweep reference: step 1 routes a non-actionable unverified or situational fact to a volatile remark
  (`devkit docs remarks add`) instead of feedback (Host follow-up turn).

## Planned direction

The targeted documents hold no `[planned]` rule or `status: planned` document that this change delivers or touches;
`CAP-DOCS-volatile-remarks` was written directly as `active`.

## Deferred work and follow-ups

- Scrub and apply stay deferred by Planning decisions 5 and 6 until a scrub over many remarks is reported;
  `ADR-volatile-remark-store` records the follow-up. No feedback item is opened for an untriggered deferral
  (`ADR-dismiss-untriggered-feedback`).
- `FB-handoff-rewrites-remark-files`: the devkit-spec handoff skip of remark stores (denied path in this unit).
- Host follow-up turn: tasks.md follow-up items 1, 2 and 4 are reflected above; item 3 stays
  `FB-handoff-rewrites-remark-files`.

## Source feedback

None: the proposal carried no source feedback.
