---
id: PROP-capability-rule-ids-target
title: Capability rule IDs target blueprint
summary: "Plans the Living Spec and bundle changes that give capability rules CAP-X#slug IDs and let resolve, refs and the rules address them."
status: draft
proposal: PROP-capability-rule-ids
targets:
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
  - file: docs/capabilities/documents/CAP-DOCS-document-lookup.md
  - file: docs/capabilities/governance/CAP-GOV-spec-rules.md
  - file: docs/capabilities/viewer/CAP-VIEW-repository-viewer.md
  - file: packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/capability-writing.md
  - file: packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/templates/capability.md
---

# [PROP-capability-rule-ids-target] Capability rule IDs target blueprint

This is the future contract for `PROP-capability-rule-ids`; the owner documents stay unchanged during Planning. The
decisions are `PADR-capability-rule-ids` (identity) and `PADR-rule-references` (references and lookup).

## 1. `CAP-DOCS-document-model`

| Section | Change | Statement owner |
| --- | --- | --- |
| New 3.6 Capability rules | Population (column-0 numbered item with a leading bold span, any section, masked lines excluded; bullets, nested and unnamed items are not rules), name (the bold span only), slug normalization and grammar, ID `<CAP ID>#<slug>`, extent, purely computed, duplicates reported by `RULE-capability-rule-ids` | `PADR-capability-rule-ids` |
| 3.3 rule 3 Prose references | A code span or bracket may hold a capability ID followed by `#<slug>`; only `CAP` takes a fragment | `PADR-rule-references` 1-2 |
| 3.3 rule 7 Positions | The ID offsets cover the document ID only; the reference also keeps its rule slug or none | `PADR-rule-references` 3 |
| 3.4 rules 6-8 Resolution, queries, rewriting | Rule resolution by canonical document and slug with `DOCS_RULE_UNRESOLVED` and `DOCS_RULE_DUPLICATE`; document-level queries count rule citations; rewriting keeps the fragment | `PADR-rule-references` 3-4, 7 |
| 3.5 Aliases | A rule citation's document part may be an alias. Rules have no aliases: a rename changes the ID, and a citation of the old ID is reported where `RULE-document-reference` checks and otherwise stops resolving | `PADR-capability-rule-ids` 8-9 |
| 4.x JSON, errors, library | Reference objects gain `rule`; the error table gains both codes; the library names the slug and rule-reference functions in `models.ids` | `PADR-rule-references` |

The memo rules of 3.4 stay as written: a memoized load returns the same rules and references as a fresh one; the
memo format version changes with the new fields.

## 2. `CAP-DOCS-document-lookup`

- Give bold names to the 3.2 and 3.3 items this change edits or adds, so the new behavior has rule IDs.
- 3.2 `resolve`: a `<CAP ID>#<slug>` argument prints `[CAP_RULE: …]` (with `document_status`) in argument order; the document part may be an
  alias; the new codes join the error rule.
- 3.3 `refs`: a rule argument narrows `--direction in` to citations of that rule and `--direction out` to references
  inside its extent; document arguments keep their meaning and now include rule citations in `count`.
- 4.2 text, 4.3 JSON (`rules` array of resolve; `rule` key of reference objects), 4.4 exit codes, 4.5 errors:
  as in `PADR-rule-references` 5-7.

## 3. `CAP-GOV-spec-rules`

- Catalog row for `RULE-capability-rule-ids`: linter, error, capability documents; reports an empty slug and a slug
  shared by two rules of one document; no fix.
- `RULE-document-reference`: reports a rule citation whose fragment is not a valid slug or whose slug its capability
  does not declare, in documents and in the ID-free files it already checks; the bracket fix converts the whole
  citation, fragment included.

## 4. `CAP-VIEW-repository-viewer`

Rename rule 3 of section 4.4 from **Identity** to **Supersession identity**, removing the only in-document
collision. No behavior changes.

## 5. Bundle assets (`devkit-docs` docs bundle)

- `capability-writing`: the bold name is the rule's ID source (`<CAP ID>#<slug>`); keep it short and unique within the
  document; put any marker after the bold span; renaming changes the ID and keeps no alias, so update every citation
  of the old ID in the same change (search the old ID; the checks catch only documents, steering files, quick
  references and, later, test markers, not bundle assets, source comments or docstrings); cite a rule as
  `<CAP ID>#<slug>`; give an unnamed numbered item a bold name when something must point at it.
- Capability template: next to the `[Rule N Name]` placeholders, state that the name derives the rule ID.

## 6. Placeholder repair

Once fragments parse, an exact code span or bracket holding a sample capability ID with a fragment (for example in
the `PROP-proposal-lifecycle-capability-split` text or a later proposal) cites a missing document. Development
rewrites every such span left in current documents of its base into the non-ID form `<CAP ID>#<slug>`; a span in an
open spec bundle is a scope extension it reports.

## 7. Design, domain and operations

Unaffected: the only design and domain documents cover the `delivery` and `distribution` areas, and no operations
document routes document lookup (the five cover assignment attention, distribution sync, host hooks, MCP refusals and
search routing). Search keeps indexing rule text lexically with no contract change (`CAP-DOCS-document-search`).
`UC-find-the-right-documents` keeps its steps: rule lookup uses the same `resolve` and `refs` commands.
