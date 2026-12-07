---
reconcile_id: REC-active-work-cli-overlay
status: resolved
targets:
  - file: docs/architecture/ARCH-04-1-ecosystem-boundaries.md
    resolution: modified
  - file: docs/architecture/ARCH-05-2-components.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-proposal-planning.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-spec-bundles.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-contract-evidence.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-document-lookup.md
    resolution: modified
  - file: docs/decisions/2026-12/20261207-active-work-overlay.md
    resolution: modified
  - file: packages/devkit-docs/README.md
    resolution: modified
formal_docs:
  design: "none: the three DESIGN documents (DESIGN-distribution-file-directory-replacement, DESIGN-proposal-handoff, DESIGN-workflow-stage-evaluation) cover distribution file replacement, proposal handoff and stage evaluation; the provider reuses the scope readers without changing them"
  domain: "none: DOMAIN-delivery-relationships relates proposals, specs and their branches; the overlay reads those relations and adds no entity, state or transition"
  operations: "none: no OPS document routes document lookup or active-work discovery (the five cover assignment attention, distribution sync, host hook dispatch, MCP runtime refusals and search mode routing); the new notice and widened warning carry their own fix"
---

# Reconciliation: `SPEC-active-work-cli-overlay`

## Contract comparison

The targets follow the diff `ed41e4976..HEAD`; the blueprint is `PROP-active-work-cli-overlay-target`, and every file
it lists is a target except `ADR-rule-show`, whose "Superseded in part by" line was written at handoff and needed no
change.

- `CAP-DOCS-document-lookup`: section 3.7 rules 1 to 7 lost their markers and match
  `packages/devkit-docs/src/devkit_docs/features/documents/services/active_work.py` (`ACTIVE_WORK_GROUP`,
  `collect_active_work`: `call_extensions` order, exact `by_path` match, first provider kept per work ID, items ordered
  by work ID then `ref`, `OverlayFailedWarning` with `extension: <name>`, one `ActiveWorkPartialNotice` per provider
  with skipped sources) and `models/active_work.py` (`provider_result`). Rule 7 matches `ListDocumentsUseCase`
  (`active_work` option filters `matching` before paging; no provider call without it). Frontmatter summary,
  sections 1 and 2 (In-Scope, the provider's computation Out-of-Scope), 3.4 rules 2 and 4, 3.5 rules 3 and 4, 4.1,
  4.2, the 4.3 `list` row and the 4.5 `DOCS_OVERLAY_FAILED` and `DOCS_ACTIVE_WORK_PARTIAL` rows follow the blueprint
  and `features/documents/cli/commands.py`. Section 3.6 rule 7 stays.
- `CAP-DOCS-contract-evidence`: **Rule or document arguments** and **Collection only for rules** replaced **Rule
  arguments only** and **One collection per call** in place, under the replaced names, so the rule IDs
  `rule-arguments-only` and `one-collection-per-call` stay and rules 3 to 8 keep their numbers; rules 9 to 11
  (**Document lookup**, **Active work of a rule's capability**, **Active work beside markers**) lost their markers.
  They match `features/evidence/usecases/show.py` (`DOCUMENT_KINDS`, `_resolve` before any collection, collection only
  when a rule is named, `active_work` keyed by document in first-argument order, rule capabilities included) and
  `cli/show.py`. The later planned rules of `PROP-external-evidence-source-scoping` and
  `PROP-decouple-planned-rule-markers` moved from 14-16 to 12-14 without text change. Frontmatter summary, sections 1
  and 2, the 3.5 heading, 4.2, 4.4, 4.5 `show` JSON, 4.6, the 4.7 `ARGUMENT_INVALID`, `DOCS_OVERLAY_FAILED` and
  `DOCS_ACTIVE_WORK_PARTIAL` rows and the section 5 document lookup example follow the blueprint.
- `CAP-DLV-proposal-planning` rules 18 to 21 and `CAP-DLV-spec-bundles` rule 10 lost their markers and match
  `packages/devkit-spec/src/devkit_spec/features/scope/services/active_work.py`: the checkout's units from the indexed
  documents, local `refs/heads/plan-*`/`dev-*` tips through `TreeReader` (no fetch, no remote-tracking ref, no other
  worktree), `_order` per slug, proposals suppressed by any spec of the slug, `reviewing`/`accepted` proposals with
  `target-docs.md` targets and exact `docs/` owns files, open specs with `reconcile.md` targets else `target-docs.md`
  targets (`declared_targets` in `services/declarations.py`), a 5-second `Deadline`, skipped branches for the budget,
  unreadable trees and ambiguous slugs, nothing skipped outside Git or for a branch without a unit. Section 2
  In-Scope of both and the 4.11 Library entry point name the provider, registered in
  `packages/devkit-spec/pyproject.toml`.
- Review fixes: `CAP-DOCS-document-lookup` section 3.6 rule 5 lists `active_work` among the reserved fields
  (`RESERVED_FIELDS` in `usecases/browse.py`), and `CAP-DLV-proposal-planning` rule 21 states the checkout's reused
  slug handling (`_checkout`, `_Holding.ambiguous`).
- `ADR-active-work-overlay`: its two references to "section 3.5 rules 9 to 13" now read "rules 1, 2 and 9 to 11"
  after the in-place replacement (reference repair; the decision is unchanged).
- `ARCH-04-1-ecosystem-boundaries`, `ARCH-05-2-components` (group list, diagram edge, the inversion paragraph) and
  `packages/devkit-docs/README.md` name `devkit.docs.active_work` and `show` on document IDs. `.devkit/architecture.toml`
  is unchanged: the contract is exported from `devkit_docs.features.documents`, which `evidence` already imports, and
  the provider lives in `devkit_spec.features.scope`, whose edges already cover its imports.
- Wording against the planned text: none of substance. The spec's Assumptions record the provider result shape, one
  partial notice per provider, the `show` line order and the JSON `active_work` keys, which the 4.4 and 4.5 text
  states.

## Unaffected

- Use cases: `UC-find-the-right-documents` finds a document from an ID, path or code path; seeing concurrent work is
  not one of its steps or extensions, and its `list` scenarios are unchanged (default `list` output and cost are
  unchanged).
- `docs/steering/glossary.md`: "active work" is used in its plain sense in the capabilities; no glossary term changes.
- `ARCH-05-1-containers` (container view of devkit-docs) still names `devkit.docs.status_overlay` as the way a delivery
  package changes `list`'s shown status; that sentence stays true, the component-level inversion points are listed in
  `ARCH-05-2-components`, and the file is outside this spec's declared scope. The Host may add the second group there.
- Evidence source collection (`CAP-DOCS-contract-evidence` 3.3 and 3.7) is untouched.

## Entrypoints

`devkit spec entrypoints derive` proposed the touched directories for all four capabilities. Written: the doorway
`packages/devkit-docs/src/devkit_docs/features/documents/services/active_work.py` on `CAP-DOCS-document-lookup` and
`packages/devkit-spec/src/devkit_spec/features/scope/services/active_work.py` on `CAP-DLV-proposal-planning`.
Rejected: the broad `features/documents/`, `features/evidence/` and `features/scope/` directories (shared by other
capabilities), tests, the README and `pyproject.toml`; `CAP-DOCS-contract-evidence` already lists `features/evidence/`
and `CAP-DLV-spec-bundles` rule 10 is served by the provider `CAP-DLV-proposal-planning` now points at.

## Source feedback and deferred work

- No source feedback was carried from the proposal; `FB-planned-rule-cli-citation-guidance` stays open (bundle
  guidance outside this spec).
- Other proposals' blueprints cite `CAP-DOCS-contract-evidence` section 3.5 rules 14 to 16 by number
  (`PROP-external-evidence-source-scoping`, `PROP-decouple-planned-rule-markers`); those rules are now 12 to 14.
  `docs/proposals/` is outside this spec's write scope, so the Host carries the renumbering when it integrates them.
