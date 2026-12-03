---
id: PADR-rule-references
title: Rule references in the document model and lookup
summary: 'References and lookups address a rule as a fragment of its capability ID: the reference keeps the document ID as its target and adds the rule slug, and devkit docs resolve and refs accept CAP-X#slug with their own error codes.'
proposal: PROP-capability-rule-ids
status: draft
created_at: 2026-12-03
---

# [PADR-rule-references] Rule references in the document model and lookup

## 1. Context & Problem Statement

`PADR-capability-rule-ids` gives each capability rule the ID `CAP-X#slug`. Today the document model recognizes a
reference only when a code span or bracket holds exactly one ID, so `` `CAP-X#slug` `` is masked as ordinary code:
it creates no reference, `refs` does not see it and `RULE-document-reference` does not check it. `devkit docs
resolve` and `refs` fail such an argument with `DOCS_ID_UNRESOLVED`. The reference record's `target` and its
character offsets are read by the rename fix and by `devkit-spec` and `devkit-adaptive` helpers. This decision
fixes how a rule reference is parsed and stored, which feature owns it, and the command surface of rule lookups.

## 2. Decision Drivers

- Keep every existing consumer of `Reference.target`, `is_id` and the document JSON records unchanged.
- A rule citation is also a citation of its capability, so document-level `refs` and reference checks keep working.
- Agent output contract: one sentinel line per result, one JSON object, stable `UPPER_SNAKE` codes, exit `2` when a
  lookup cannot run (`ARCH-08-1-agent-output`, `CAP-CLI-agent-cli-toolkit`).
- No new `feature_dependencies` edge and no import cycle (`ARCH-05-2-components`).

## 3. Considered Options

| Option | Effect on consumers | Cost | Risk |
| --- | --- | --- | --- |
| A. `target` stays the written document ID; a new `rule` field holds the slug or null | Additive JSON key; the rename fix rewrites only the ID span and keeps the fragment | Parser, record, codec and query changes in one feature | None found |
| B. `target` becomes `CAP-X#slug` | Every target comparison, the rename mapping and the alias mapping must split it | Same parser work plus every consumer | Silent misses where a consumer compares targets with document IDs |
| C. A separate rule-reference list beside `references` | Document-level `refs` stops counting rule citations unless merged | Two parallel query paths | Drift between the two lists |

Error codes: reusing `DOCS_ID_UNRESOLVED` for an unknown slug was weighed against new codes; a missing rule needs a
different action (check the rule name) from a missing document, so new codes are chosen.

Owning feature: governance already depends on `devkit_docs.features.documents`, so placing rule parsing in governance
would need a reverse edge (a cycle); a new feature adds edges with no gain at this size.

## 4. Decision Outcome

Chosen option: A, owned by `devkit_docs.features.documents`; the checks stay in `devkit_docs.features.governance`
over its existing edge.

1. **Grammar**: a rule reference is a capability ID, `#`, and a slug of `PADR-capability-rule-ids`. Only the `CAP`
   prefix takes a fragment; any other `ID#…` stays non-reference text as today. The grammar and the slug function
   live in the public module `devkit_docs.features.documents.models.ids`, so later proposals import one
   implementation; `is_id` and `ID_PATTERN` stay unchanged.
2. **Prose forms**: `` `CAP-X#slug` `` is the canonical form and `[CAP-X#slug]` the bracket form, under the
   existing prose exclusions; `devkit rules fix` converts the bracket form and keeps the fragment. Frontmatter
   relation fields keep holding document IDs only.
3. **Reference record**: `target` is the written document ID with its offsets; the new `rule` field holds the slug
   or null, and its JSON key `rule` is added to every reference object. Document-level queries count a rule citation
   as a reference to its capability.
4. **Rule records**: the index exposes each capability's rules (slug, name, line, extent) and resolves
   `(canonical document, slug)`; rules are derived during parsing and the parse memo keeps its contract (a memoized
   load returns the same rules as a fresh one).
5. **`devkit docs resolve`**: an argument `CAP-X#slug` (the document part may be an alias) prints
   `[CAP_RULE: CAP-X#slug document=CAP-X status=<document status> path=<path> line=<n> name="<name>"]`, adding
   `alias=<alias>` when one was written, in argument order with the `[DOCUMENT: …]` lines. JSON adds a `rules` array
   beside `documents`, each item `{id, document, slug, name, path, line, status, alias}`.
6. **`devkit docs refs`**: for `CAP-X#slug`, `--direction in` lists the documents whose references cite that rule
   and `--direction out` the references written inside the rule's extent, with the existing `[REF: …]` lines, paging
   and JSON page shape; the JSON `id` is the canonical rule ID.
7. **Errors**: the document part fails as today (`DOCS_ID_UNRESOLVED`, `DOCS_ID_DUPLICATE`). A resolved capability
   with no rule of that slug, or a fragment that is not a valid slug, fails with `DOCS_RULE_UNRESOLVED`
   (`INPUT_ERROR`, exit `2`); several rules of the document with that slug fail with `DOCS_RULE_DUPLICATE`
   (`MAINTENANCE`, exit `2`). Both list `[TARGET]` like the document codes.
8. **Checks**: `RULE-document-reference` reports a rule citation whose slug the target capability does not declare,
   in documents and in the ID-free files it already checks. The new `RULE-capability-rule-ids` (linter, error)
   reports invalid and duplicate slugs in capability documents. Neither adds a fix.

## 5. Consequences

- Good: existing consumers keep their behavior; renaming a capability carries its rule citations along.
- Good: later proposals get rule text, extent and in-rule citations from one index.
- Bad: the reference JSON gains a key and the lookup tables in `CAP-DOCS-document-model` and
  `CAP-DOCS-document-lookup` grow two codes and one sentinel kind (`CAP_RULE`, because `devkit rules list` already prints `[RULE: …]`).
- Neutral: the viewer keeps rendering a rule citation as plain code until a later change links it.

## 6. Confirmation

Unit tests of the parser and index (fragment spans, bracket form, alias document part, masked spans); integration
tests of `resolve` and `refs` text and JSON with both new codes; rule tests beside `RULE-capability-rule-ids` and the
extended `RULE-document-reference`; `just test-affected` across `devkit-spec` and `devkit-adaptive`.
