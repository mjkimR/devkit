---
id: PROP-knowledge-documents-target
title: External knowledge document contracts
status: draft
proposal: SPEC-knowledge-documents
created_at: 2026-12-28
targets:
  - file: docs/behavior/capabilities/documents/CAP-DOCS-document-model.md
  - file: docs/behavior/capabilities/documents/CAP-DOCS-documentation-ownership.md
  - file: docs/behavior/capabilities/documents/CAP-DOCS-document-lookup.md
  - file: docs/behavior/capabilities/documents/CAP-DOCS-namespaces.md
  - file: docs/behavior/capabilities/documents/CAP-DOCS-document-search.md
  - file: docs/behavior/capabilities/documents/CAP-DOCS-contract-evidence.md
  - file: docs/behavior/capabilities/documents/CAP-DOCS-docs-bundle.md
  - file: docs/behavior/capabilities/governance/CAP-GOV-spec-rules.md
  - file: docs/system/designs/documents/DESIGN-document-graph-refresh/design.md
  - file: docs/reference/development/reference/docs.md
---

# [PROP-knowledge-documents-target] External knowledge document contracts

These rule drafts apply on delivery. Preserve the current rule names for replacements.
The [worked examples](../../../docs/reference/materials/2026-12/20261228-knowledge-documents/entry-trial.md) exercise the proposed format.

## 1. Capability changes

### `CAP-DOCS-documentation-ownership`

Add a row to the fact-type table for reusable external findings. Keep project meaning at
the domain model and glossary, policy at its existing owner and raw evidence in materials.

1. **External meaning**: Authors MUST keep each external sense in one knowledge page or glossary entry.
2. **Adoption boundary**: WHEN a project adopts or narrows a sense, authors MUST cite the project owner for that decision.
3. **Promotion**: WHEN moving an entry to a page, authors MUST transfer the explanation and evidence and repair current citations in the same change.

### `CAP-DOCS-document-model`

Append `KN` / `knowledge` to the kind table and update the field and JSON tables.
This supporting kind requires a summary and a heading ID. It has no area, lifecycle status,
archive destination, numbered rules or entrypoints. Keep path checks separate from identity
parsing. `aliases` uses the common same-prefix contract. `related` accepts knowledge document
IDs only on knowledge sources. Keep all other relation and provenance contracts.

1. **Knowledge addresses**: Authors MUST place a knowledge file in `<docs-root>/reference/knowledge/<topic>/` as `KN-<slug>.md` matching its ID or as the topic's single `glossary.md` with its own ID. `RULE-id-convention`
2. **Knowledge names**: Authors MUST use lowercase ASCII letters and digits separated into words by single hyphens for topics, knowledge slugs and entry keys, with a letter in the first word. `RULE-id-convention`
   Reserve the exact topic `materials` and page names excluded by `CAP-DOCS-document-model#index-exclusions` such as `KN-frame-template.md`.
3. **Summary and language**: Replaces **Summary**. Authors MUST supply a one- or two-sentence English `summary` for every kind already requiring one and for knowledge. `RULE-document-summary`
   Retain the existing list, Adaptive omission, English requirement on supplied summaries and search role.
   Keep titles and bodies unrestricted by language except for the knowledge fields below.
4. **Knowledge header**: Authors MUST supply English-only frontmatter following the knowledge schema below. `RULE-spec-format`
5. **Entry extent**: WHEN reading a glossary, the parser MUST associate each unfenced column-zero `## <English name> {#<key>}` heading with its body up to the next such heading level or end of file.
6. **Evidence coverage**: Authors MUST identify at least one supporting passage and its limits for each external claim.
7. **Knowledge relations**: Replaces **Relation fields**. The parser MUST retain all existing field shapes, scope, issue handling and edge types and additionally parse `related` on knowledge documents as a list of document IDs targeting knowledge. `RULE-document-reference`
8. **Prose citations**: Replaces **Prose references**. The parser MUST recognize whole ID spans and bracket forms as before, including `CAP` and `INV` rule citations, and additionally recognize `KN` citations with a fragment through the same closing delimiter, even when malformed. `RULE-document-reference`
   Preserve exclusions, canonical code spans and bracket repair. All other prefixes still take no fragment.
9. **Citation offsets**: Replaces **Positions**. The parser MUST retain field, one-based line and column and document ID offsets including frontmatter quotes, with the written fragment and end offset for rule or entry citations.
   Keep `target` as the document ID. Expose optional `entry` separately from `rule`. Set both null for bare IDs.
10. **Entry resolution**: WHEN resolving a knowledge fragment, the index MUST resolve the document by `CAP-DOCS-document-model#resolution` first and then match exactly one entry key in that glossary.
11. **Entry references**: The index MUST count entry citations toward the parent document and restrict incoming entry queries to the exact key on that canonical document and outgoing entry queries to the entry extent.
12. **Entry repairs**: WHEN a reference fix canonicalizes an alias or bracket form, it MUST preserve the written entry fragment and rewrite only the parsed span. `RULE-document-reference`
13. **Graph fragment failure**: Replaces **Graph target resolution**. IF a document, rule or entry cannot resolve uniquely, THEN the graph MUST record the failure at that level while retaining a uniquely resolved document.
14. **Memo parity**: Replaces **Parse memo**. The index MUST retain the existing path, exact-text digest, parser fingerprint, safe storage and failure contracts with the next codec version preserving entry records, citations and offsets alongside all existing fields.
    Keep document, non-document, malformed and unstorable cases. Discard incompatible entries following the existing memo rules.

#### Knowledge schema

Use the common YAML grammar. Require `id`, `type`, `title`, `summary` and `when`.
Use nonblank strings for names and descriptions. `when` is a nonempty list of nonblank strings
describing use situations. Optional `terms` lists alternate English expressions, one nonblank
string per item. Optional `related` and `aliases` use full IDs. Retain common optional metadata
where applicable. Use `# [<ID>] <Title>`. Only `glossary.md` takes `type: glossary`.
Pages take `concept`, `method`, `pattern`, `standard` or `case`.

A glossary has at least one entry. Each entry has one nonblank English `Definition:` line
and one or more English `When:` lines. Allow repeated `Terms:` lines, one English expression
each. In either template use optional `Equivalent:` lines in the body for translated spellings.
Only the glossary's level-two headings declare keys. Ignore fenced blocks and comments as
in prose scanning. Keep the entry address independent of position and display text.

Attach evidence directly below the claim or group it supports. Use one line per source.

```text
Evidence: <source> | <passage> | <version> | <YYYY-MM-DD> | <limits>
```

Use five nonblank, pipe-free cells. The source is a code-span material ID or an absolute
HTTP(S) URL with a host. Use a revision or `unversioned` when no version exists. The date is
the calendar day checked. The passage locates the section, page or sample. Each set of
conditions has its own limits. Keep conflicting results separately attributable.

### `CAP-DOCS-namespaces`

Update the directory inventory in the Rules section to include `reference/knowledge/` at
both roots and point to the applicable checks in `CAP-GOV-spec-rules`. The membership,
selection, project background register and global identity rules are unchanged.

### `CAP-GOV-spec-rules`

Extend the corresponding rule scopes and finding tables to include knowledge at both roots.
Preserve snapshot readers, namespace selection for checks, current targeting, history and
materials exemptions. Keep each condition with the named check.

1. **Knowledge placement**: IF a knowledge file violates the address or name grammar, THEN `RULE-id-convention` MUST report its location and expected form without inventing a new identity.
2. **Knowledge structure**: IF a targeted knowledge file lacks a valid header, matching H1, required entry line or well-formed evidence row per page or entry, THEN `RULE-spec-format` MUST report the offending field or section without an automatic fix.
3. **Knowledge summary**: `RULE-document-summary` MUST apply its required summary, Latin-letter and configured length checks to knowledge.
4. **Knowledge script**: IF any other knowledge frontmatter string contains non-Latin letters, THEN `RULE-spec-format` MUST identify its field and direct authors to put translations in the body.
5. **Knowledge anchors**: IF a glossary heading has a missing, invalid or repeated key, THEN `RULE-id-convention` MUST report the offending lines including all duplicate declarations.
6. **Knowledge targets**: IF a current local citation, related ID or material source is missing, ambiguous or of the wrong kind, THEN `RULE-document-reference` MUST report the source location and unresolved target.
7. **Material boundaries**: Replaces **Materials**. The checks MUST retain the free-form exemption with its identity, typed relation and milestone exceptions, except for reserved knowledge placement and the knowledge subtree of a package named `materials`.
   Within knowledge, check a forbidden `materials` topic at the path boundary only.
   Leave unrelated material directories and their contents alone. A registered package
   named `materials` keeps ordinary knowledge checks under its `reference/knowledge/`.
8. **Selected identity loss**: WHEN an exact selected change removes a knowledge ID, alias or entry, or a material identity used as knowledge evidence, and leaves a current citation unresolved, the docs bundle MUST report the lost identity at the changed declaration with the citing location. `RULE-knowledge-reference-change`

Add `RULE-knowledge-reference-change` as a change-scoped linter error with no fixer.
Ordinary reference checks still report only on selected present sources under
`CAP-GOV-spec-rules#targeting`. For an untouched current source, including configured quick
references and background citations, the companion check uses the same citation resolver.
It reports on the selected change, including a deletion's old path and line. Attach the
intersecting before-side declaration span under `CAP-GOV-rule-authoring#exact-construct-evidence`.
Use the captured pair and run index under `CAP-GOV-evaluation-lifecycle#exact-source-pair`.
Respect exclusions and history. Skip unavailable pairs under
`CAP-GOV-evaluation-lifecycle#unavailable-evidence`. A move preserving resolution passes.
A full `devkit rules check` still finds dangling references at their sources independently.
Neither check edits an untouched file or the original material.

Reject malformed evidence lines even when another line is valid. Do not fetch URLs.
Review language, duplicate meaning, applicability, passage accuracy and coverage of each
claim manually. A script check alone cannot certify English.

### `CAP-DOCS-document-lookup`

Extend scope and interface tables for topic selection and entry results. Add this filter to the scope and retain the exclusions for use case, capability and sort flags.
Derive the topic from the parent directory at either docs root. Resolve globally before filtering a view.

1. **Kinds including knowledge**: Replaces **Kinds**. `list` MUST accept the current kind set plus `knowledge`, retaining the all-kinds default.
2. **Topic filter**: Replaces **Filters**. `list` MUST combine all existing filters as before and, when given `--topic <topic>` with `knowledge`, intersect the exact topic with that result before ordering and paging.
3. **Topic arguments**: IF `--topic` is `materials` or has an invalid name or the kind selection differs from knowledge alone, THEN `list` MUST exit 2 with `ARGUMENT_INVALID`.
4. **Entry locations**: WHEN resolving a glossary entry, `resolve` MUST return its canonical address, document ID, path, heading line, display name and any alias in argument order.
5. **Entry lookup errors**: IF a resolved document lacks the requested entry, the key is malformed or the key repeats, THEN lookup MUST report `DOCS_ENTRY_UNRESOLVED` for absent or malformed keys or `DOCS_ENTRY_DUPLICATE` with all declaration lines for collisions and exit 2.
6. **Entry paging**: WHEN `refs` targets an entry, it MUST apply the existing reference grouping and paging to the entry references, retaining the canonical full address in JSON and continuation commands.
7. **Knowledge reads**: WHEN a list explicitly includes knowledge or a resolve, refs or show request includes a knowledge address, devkit-docs MUST write no index, catalog or parse memo, including during built-in overlay calls and failures.

Retain document errors first, `resolve` partial success, `refs` direction and alias semantics.
Unknown valid topics give an empty page. Keep the existing document row shape and use the
reported path for the topic. The `show` result carries the type and topic.
Classify a missing entry as `INPUT_ERROR` and direct the caller to show its glossary.
Classify duplicate keys as `MAINTENANCE` and point to each declaration.
Use `[KNOWLEDGE_ENTRY: ...]` for entry resolution with matching JSON fields
`id`, `document`, `path`, `line`, `name` and optional `alias`.
Generic loads without a knowledge selector keep `CAP-DOCS-document-model#memo-writes`.

### `CAP-DOCS-document-search`

The existing kind filter gains knowledge through the shared kind table. Keep its document-level
candidate and field rules until the separate retrieval work. No ranking change here.

1. **Explicit knowledge selection**: WHEN `search` includes `--kind knowledge`, the command MUST use the same non-writing index read as explicit knowledge lookup.

### `CAP-DOCS-contract-evidence`

Extend `show` scope, text, JSON and error tables. Preserve original handling for every
previously valid call. Keep the parent document's active work under `ADR-active-work-overlay`.

1. **Lookup arguments**: Replaces **Rule arguments only**. `show` MUST resolve all legacy arguments and knowledge IDs, aliases and entries before collection, retaining first occurrence order, first alias, existing invalid-kind errors and exit 2 on any argument error.
2. **Separate test collection**: IF a request combines a knowledge address with a rule ID, THEN `show` MUST return `ARGUMENT_INVALID` with separate example invocations before running collection.
3. **Read knowledge**: WHEN showing knowledge, `show` MUST return the canonical identity, topic, type, path, line, title, parent active work and the selected text with its evidence in both formats.
4. **No test status for entries**: WHEN showing only knowledge and other document arguments, `show` MUST perform no test collection.

Use `[KNOWLEDGE: ...]` with the selected Markdown and the same data in JSON.
An entry returns only its own extent. A page or glossary ID opens the document.
For mixed test requests offer `devkit docs show <knowledge-address>` and
`devkit docs show <rule-ID>` separately. Rule lookup can invoke external test tools.

### `CAP-DOCS-docs-bundle`

1. **Knowledge templates**: The docs bundle MUST ship unseeded `knowledge.md` and `knowledge-glossary.md` templates with the shared fields, per-type prompts and evidence rows.

List the companion rule in the bundle and CLI reference inventories. Update template inventory and point the writing guidance to the ownership distinction.
Keep knowledge out of automatic background lists.

## 2. Use cases

`UC-find-the-right-documents` already covers following references across namespaces.
The examples test another address within that goal. No screen, actor or workflow changes.

## 3. Architecture and decisions

`ADR-knowledge-entry-references` narrows the residual prose exclusion of `ADR-rule-references`.
Keep `ADR-invariant-documents` rule ownership and `ADR-document-system` reader behavior.
At promotion add the reciprocal partial pointer to `ADR-rule-references` via the decision process.

The architecture inventory for kind, glossary, fragment, index, memo, background and material
cuts across `ARCH-05-1-containers`, `ARCH-05-2-components` and the existing bundle and
command contracts. The documents feature still owns grammar and lookup. Governance and evidence
consume it through existing edges. Templates are unseeded and no guidance block grows.
Keep `ARCH-08-1-agent-output`, `CAP-ADV-agent-advisory-protocol` and
`CAP-CLI-agent-cli-toolkit` unchanged. No new package, feature, dependency edge or service.

## 4. Development conventions and governance

Update `docs/reference/development/reference/docs.md` with usage, fields, text and JSON,
error remedies and both templates. Align the devkit-docs README and docs bundle instructions.
Run document rules on both roots, the staged snapshot and edited targets. Test cold and warm
lookup, mixed calls, failure cleanup and rule collection separately. Preserve all existing
non-knowledge requests and data under `global/intent/release-compatibility` Priority.

## 5. Before and after

| Task | Current | Proposed |
| --- | --- | --- |
| Cite a short external sense | Point to material and explain the location | Resolve one explicit key and inspect the source row |
| Refine a heading | A text locator can break | Keep the key |
| Move a page | Repair path references | Retain the ID and derive the topic |
| Look up knowledge | Default loaders may refresh the memo | Use exact-text reuse without writes |

## 6. Maintenance

- **Domain.** `CAP-DOCS-documentation-ownership` owns external versus project authority.
  The distinction concerns authorship and navigation. No state or project domain relationship
  changes in the delivery or distribution domain models. Verify a conflicting external example
  leaves the project decision in force.
- **Design.** Update `DESIGN-document-graph-refresh` from the document reference record and
  comparison output. Use the existing target fragment and failure reason for unresolved entries,
  keeping rule fields clear. Replay the unchanged-source deletion with `graph changes` and
  `graph detail`. Update the memo codec with its owning model and verify fresh-load parity.
  The scoped reader mechanism remains local to devkit-docs. Test cleanup after provider failure.
- **Operations.** The read path adds no store, model installation or recovery procedure.
  `OPS-search-mode-and-model-routing` still concerns search. Lookup errors already route the
  agent to the affected document or argument. Verify the locations and fixes in both formats.
