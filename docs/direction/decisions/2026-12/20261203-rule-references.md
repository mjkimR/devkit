---
id: ADR-rule-references
title: Rule references in the document model and lookup
summary: 'References and lookups address a rule as a fragment of its capability ID: the reference keeps the document ID as its target and adds the rule slug, and devkit docs resolve and refs accept CAP-X#slug with their own error codes.'
proposal: SPEC-capability-rule-ids
status: accepted
created_at: 2026-12-03
---

# [ADR-rule-references] Rule references in the document model and lookup

Superseded in part by `ADR-knowledge-entry-references`: the exclusion of knowledge document fragments from prose references in clause 1.

Superseded in part by `ADR-invariant-documents`: clauses 1 and 4 to 8, that only the `CAP` prefix takes a fragment and that rule records, `resolve`, `refs`, their errors and the rule ID check cover capability rules only.

## 1. Context & Problem Statement

`ADR-capability-rule-ids` gives each capability rule the ID `<CAP ID>#<slug>`. Today the document model recognizes a
reference only when a code span or bracket holds exactly one ID, so `<CAP ID>#<slug>` is masked as ordinary code:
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
| B. `target` becomes `<CAP ID>#<slug>` | Every target comparison, the rename mapping and the alias mapping must split it | Same parser work plus every consumer | Silent misses where a consumer compares targets with document IDs |
| C. A separate rule-reference list beside `references` | Document-level `refs` stops counting rule citations unless merged | Two parallel query paths | Drift between the two lists |

Error codes: reusing `DOCS_ID_UNRESOLVED` for an unknown slug was weighed against new codes; a missing rule needs a
different action (check the rule name) from a missing document, so new codes are chosen.

Owning feature: governance already depends on `devkit_docs.features.documents`, so placing rule parsing in governance
would need a reverse edge (a cycle); a new feature adds edges with no gain at this size.

## 4. Decision Outcome

Chosen option: A, owned by `devkit_docs.features.documents`; the checks stay in `devkit_docs.features.governance`
over its existing edge.

1. **Grammar**: a rule citation is a capability ID, `#`, and a fragment: every character up to the end of the code
   span or bracket. Only the `CAP` prefix takes a fragment; any other `ID#…` stays non-reference text as today. A
   fragment that is not a valid slug of `ADR-capability-rule-ids` (for example a copied rule name with capitals, or a
   section number) is still a citation, so the checks can report it. The grammar, the slug function and the slug
   validity test live in the public module `devkit_docs.features.documents.models.ids`, so later proposals import
   one implementation; `is_id` and `ID_PATTERN` stay unchanged.
2. **Prose forms**: a single-backtick code span holding exactly one citation is the canonical form and the same
   citation in square brackets the bracket form, under the existing prose exclusions. `devkit rules fix` converts
   the bracket form to the code-span form over the whole citation, fragment included. Frontmatter relation fields
   keep holding document IDs only. Placeholders in prose and guidance use a non-ID form such as `<CAP ID>#<slug>`.
3. **Reference record**: `target` is the written document ID with its offsets; the new `rule` field holds the
   fragment as written or null, and the record keeps the offset where the fragment ends, which the bracket fix and
   the parse memo use. The JSON key `rule` is added to every reference object. Document-level queries count a rule
   citation as a reference to its capability.
4. **Rule records**: the index exposes each capability's rules (slug, name, line, extent) and resolves
   `(canonical document, slug)`. Rules and the new reference fields are derived during parsing and stored by the
   parse memo under a new memo format version, so a memoized load returns the same rules and references as a fresh
   one.
5. **`devkit docs resolve`**: an argument `<CAP ID>#<slug>` (the document part may be an alias) prints
   `[CAP_RULE: <CAP ID>#<slug> document=<CAP ID> document_status=<document status> path=<path> line=<n> name="<name>"]`,
   adding `alias=<alias>` when one was written, in argument order with the `[DOCUMENT: …]` lines. JSON adds a
   `rules` array beside `documents`, each item `{id, document, slug, name, path, line, document_status, alias}`.
   The key `status` stays free for the computed rule status of `SPEC-rule-status-lookup`; the capability's own
   `status` keeps its lifecycle meaning (direction 9).
6. **`devkit docs refs`**: for `<CAP ID>#<slug>`, `--direction in` lists the documents whose references cite that
   rule and `--direction out` the references written inside the rule's extent, with the existing `[REF: …]` lines,
   paging and JSON page shape; the JSON `id` is the canonical rule ID.
7. **Errors**: the document part fails as today (`DOCS_ID_UNRESOLVED`, `DOCS_ID_DUPLICATE`). A resolved capability
   with no rule of that slug, or a fragment that is not a valid slug, fails with `DOCS_RULE_UNRESOLVED`
   (`INPUT_ERROR`, exit `2`); several rules of the document with that slug fail with `DOCS_RULE_DUPLICATE`
   (`MAINTENANCE`, exit `2`). Both list `[TARGET]` like the document codes.
8. **Checks**: `RULE-document-reference` reports, in documents and in the ID-free files it already checks, a rule
   citation whose fragment is not a valid slug and one whose slug the target capability does not declare; it fixes
   only the bracket form. The new `RULE-capability-rule-ids` (linter, error) reports invalid and duplicate slugs in
   capability documents and has no fix.
9. **Placeholder repair**: making fragments parse turns any exact placeholder span such as a sample capability ID
   with a fragment into a citation of a missing document. The Development that lands the parser rewrites such spans
   left in current documents of its base into the non-ID form, as an editorial change.

## 5. Consequences

- Good: existing consumers keep their behavior; renaming a capability carries its rule citations along.
- Good: later proposals get rule text, extent and in-rule citations from one index.
- Bad: the reference JSON gains a key and the lookup tables in `CAP-DOCS-document-model` and
  `CAP-DOCS-document-lookup` grow two codes and one sentinel kind (`CAP_RULE`, because `devkit rules list` already prints `[RULE: …]`).
- Neutral: the viewer keeps rendering a rule citation as plain code until a later change links it.

## 6. Confirmation

Unit tests of the parser and index (valid and invalid fragments, bracket form, alias document part, masked spans,
the fragment end offset); a memo round-trip test with rules and rule citations; fix-convergence tests for the
bracket form with a fragment, including an alias document part (expected: the code-span form with the canonical
ID and the fragment unchanged); integration tests of `resolve` and `refs` text and JSON with both new codes; rule
tests beside `RULE-capability-rule-ids` and the extended `RULE-document-reference`; `just test-affected` across
`devkit-spec` and `devkit-adaptive`.
