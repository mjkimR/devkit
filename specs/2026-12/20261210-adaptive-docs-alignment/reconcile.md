---
reconcile_id: REC-adaptive-docs-alignment
status: resolved
targets:
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
    resolution: modified
  - file: docs/decisions/2026-12/20261209-area-rollup.md
    resolution: modified
formal_docs:
  design: "none: the change edits adaptive-dev guidance text and one ADR Confirmation; it adds no mechanism, persisted format or identity derivation, and no DESIGN document has entrypoints under packages/devkit-adaptive"
  domain: "none: no concept, identity or lifecycle changes; the document retirement and supersession concepts keep their meaning in CAP-DOCS-document-model"
  operations: "none: no symptom, evidence or recovery action changes; guidance text only"
---

# Reconciliation: `SPEC-adaptive-docs-alignment`

## Living Spec changes

- `CAP-DLV-adaptive-development#planned-direction-documents` (rule 44): states that an unmarked statement of
  unimplemented behavior in an `active` document is found by the Host's comparison with the implementation, because
  no check detects it (AC-03; agrees with `living-spec-writing`).
- `CAP-DLV-adaptive-development#planned-direction-upkeep` (rule 45): a dropped planned document is still deleted or
  retired, and a retirement follows the docs bundle's retirement procedure (`CAP-DOCS-document-model#archive-placement`)
  (AC-04). The rule keeps `ADR-adaptive-doc-first-direction` clause 4 ("deleted or retired"), so its trace holds and
  no supersession is needed.
- `ADR-area-rollup`: Confirmation reference repair only (AC-08). Status stays `accepted` with its two "Superseded in
  part" lines, because `ADR-volatile-remark-store` and `ADR-cli-leaf-pruning` each replace one clause and the
  membership, unknown-area, related-decision and opt-in clauses still hold for `AreaRollupUseCase`
  (`decision-writing` supersession rules). No Decision Outcome clause changed.

## Checked without change

- `CAP-DLV-adaptive-development#current-state-documents` (rule 31): its formal-maintenance paragraph delegates to
  `CAP-DOCS-document-model` and requires source/detail/artifact verification, ordinary link destinations and
  `undocumented` coverage; the reference still states each (assessment, rules check plus link review, support and
  provenance facts, context-map return), so the rule holds as written.
- The supersession rewording (AC-02) matches `CAP-DOCS-document-model` (role documents omit `supersedes` and
  `superseded_by`; successors go in prose and `related_*`); no capability statement changes.
- `AGENTS.md` lookup (AC-05) uses the existing `devkit docs list --file` (`CAP-DOCS-document-lookup`); no
  capability change.
- `UC-advance-an-idea`: extension 6c says dropped direction "is removed or retired", which stays compatible with
  rule 45 (a rule is removed, a planned document deleted or retired); it names no retirement procedure, so it is
  unaffected.

## Planned direction

The targets hold no `[planned]` rule or `status: planned` document this change delivers.

## Entrypoints

`devkit spec entrypoints derive` offered six new paths for `CAP-DLV-adaptive-development`, all rejected: the bundle
`AGENTS.md` is a hub file, `references/documents.md` and `roles/documenter.md` sit behind the existing
`skills/adaptive-dev/SKILL.md` doorway entrypoint, and the three test files are not doorways. No entrypoint changes.

## Source feedback

None.
