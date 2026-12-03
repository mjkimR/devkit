---
reconcile_id: REC-capability-rule-ids
status: resolved
targets:
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-document-lookup.md
    resolution: modified
  - file: docs/capabilities/governance/CAP-GOV-spec-rules.md
    resolution: modified
  - file: docs/capabilities/viewer/CAP-VIEW-repository-viewer.md
    resolution: modified
  - file: docs/usecases/documents/UC-find-the-right-documents.md
    resolution: modified
formal_docs:
  design: "none: the only DESIGN documents cover the delivery and distribution areas; no design owns the document index, parse memo or lookup commands, and the slug derivation is a capability interface (CAP-DOCS-document-model 3.6)"
  domain: "none: the only DOMAIN documents cover delivery and distribution; rule IDs add no domain entity or lifecycle"
  operations: "none: no operations document routes document lookup or the document rules; the five cover assignment attention, distribution sync, host hooks, MCP refusals and search routing"
---

# Reconciliation: `SPEC-capability-rule-ids`

## Contract comparison

The targets follow `PROP-capability-rule-ids-target` and the diff `0f775a779..HEAD`.

- `CAP-DOCS-document-model`: new section 3.6 (population, name, slug, ID, extent, computed on every parse,
  collisions) matches `models/rules.py` and `models/ids.py` (`rule_slug`, `is_rule_slug`). Section 3.3 rules 3 and 7
  state the citation grammar (`CITATION_SOURCE`, fragment excludes backticks and brackets) and the `rule` fragment
  with its end offset (`Reference.rule`, `Reference.rule_end`). Section 3.4: memo rule 3 names format version 2
  (`memo.FORMAT_VERSION`), rule 7 the rule-level queries (`rule_incoming`, `rule_outgoing`), rule 8 the
  fragment-keeping rewrite (`services/rewrite.py`), new rule 9 rule resolution (`DocumentIndex.lookup_rule`). Section
  3.5 rule 7 states rule citations with an alias document part and the no-rule-alias policy. Section 4.2 adds the
  reference key `rule`, 4.3 the two codes, 4.4 the library, and the asset paragraph now counts eleven rule assets.
- `CAP-DOCS-document-lookup`: 3.2 rules 1 to 3 (bold-named) give `[CAP_RULE: ...]` with `document_status` and the
  new codes; 3.3 rules 2, 5 and 7 give document counts including rule citations, rule errors and rule `in`/`out`;
  4.1 to 4.5 add usage, sentinel, JSON `rules` and `rule`, exit codes and error rows. Verified by
  `test_rule_lookup.py` and live runs.
- `CAP-GOV-spec-rules`: catalog rows for `RULE-capability-rule-ids` and the extended `RULE-document-reference`; 3.3
  bullet on fragments; new 3.3a for `RULE-capability-rule-ids`; 4.3 packaging and `related` lists. Verified by both
  rules' tests.
- `CAP-VIEW-repository-viewer`: rule 3 of 4.4 renamed to `Supersession identity`; no behavior change.

- `UC-find-the-right-documents` keeps its main steps (rule lookup uses the same `resolve` and `refs` commands); new
  extensions 2c and 2d route `DOCS_RULE_UNRESOLVED` and `DOCS_RULE_DUPLICATE` (scope extension recorded on Task 2.1).
- `packages/devkit-docs/README.md` (support, not a Living Spec target): the rule list now names
  `capability-rule-ids` and the previously missing `decision-supersession`, and the command line names rule IDs
  (scope extension recorded on Task 3.1).

Search keeps indexing rule text lexically (`CAP-DOCS-document-search`).

## Placeholder repair

Once fragments parse, the only exact current-document span holding a capability ID with a fragment is the example in
`ADR-capability-rule-ids` rule 4, which cites the existing rule `Workspace` of `CAP-DOCS-document-lookup` and
resolves; `docs/proposals/` and open spec bundles hold none. `devkit rules check` reports no rule citation error, so
no span was rewritten.

## Measurement

At the head the 61 capability documents hold 653 rules (`DocumentIndex` count, equal to a column-0 bold-item grep),
against 650 in 59 documents at the Planning head; the two later capabilities account for the difference. The only
duplicate slug (`identity` in `CAP-VIEW-repository-viewer`) is removed. Before: `resolve` of a rule ID failed with
`DOCS_ID_UNRESOLVED` (Planning evidence); after: it prints `[CAP_RULE: ...]`.

## Entrypoints

`devkit spec entrypoints derive` proposed 61 new pairs; none was applied. `CAP-DOCS-document-model` declares
`features/documents/` and `CAP-GOV-spec-rules` `features/governance/`, which cover the new modules;
`CAP-DOCS-document-lookup` keeps its doorway `cli/commands.py`; `CAP-VIEW-repository-viewer` changed in wording only.
Helpers, models, tests and bundle assets are not doorways.

## Source feedback

None carried from Planning.

## Deferred work

- `ARCH-05-1-containers` still says "the nine document rules" for `devkit_docs.features.governance`; it was already
  stale at the base (ten rules) and now trails by two. `docs/architecture/` is outside this unit's write scope, so
  the Host owns the one-word repair (drop the count or say eleven).
