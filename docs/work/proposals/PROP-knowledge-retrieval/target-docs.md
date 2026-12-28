---
id: PROP-knowledge-retrieval-target
title: Knowledge retrieval contracts and verification
status: draft
proposal: PROP-knowledge-retrieval
created_at: 2026-12-28
targets:
  - file: docs/behavior/capabilities/documents/CAP-DOCS-document-lookup.md
  - file: docs/behavior/capabilities/documents/CAP-DOCS-document-search.md
  - file: docs/behavior/usecases/documents/UC-find-the-right-documents.md
  - file: docs/reference/development/reference/docs.md
---

# Knowledge retrieval contracts and verification

## 1. Capability drafts

### `CAP-DOCS-document-lookup`

Extend the summary, scope, entrypoints and interface with topic counts and exact spelling lookup.
Keep document listing and repository-wide direct lookup intact.

1. **Knowledge browsing**: WHEN an agent runs `docs knowledge` or `docs terms`, the command MUST
   select current Knowledge sources under the list defaults of `CAP-DOCS-namespaces` §3.3 using
   `CAP-DOCS-document-lookup#knowledge-reads` throughout.
2. **Topic overview**: WHEN an agent runs `docs knowledge`, the command MUST count standalone pages
   and glossary entries separately per namespace and topic before paging in namespace and topic order.
3. **Sense lookup**: WHEN an agent runs `docs terms`, the command MUST list one row per standalone
   page or entry in namespace, topic, canonical address order, restricted by any exact topic and spelling.
4. **Invalid browse selectors**: IF a supplied spelling has no tokens or a supplied topic violates
   `CAP-DOCS-document-model#knowledge-names`, THEN browsing MUST exit 2 with `ARGUMENT_INVALID`.
5. **Ambiguous source identity**: IF a selected document ID or entry key is duplicated, THEN Knowledge
   browsing and Knowledge-only ranking MUST fail with the existing document or entry duplicate code
   and locations in document-first order.

Use `docs knowledge` and `docs terms [SPELLING] [--topic TOPIC]`. Both use the existing namespace
options, format and list paging (`--limit/-n` default 20, zero for all, `--offset` default zero).
Reject negative paging with `ARGUMENT_INVALID`. A continuation keeps the original filters.
Return `[TOPIC]` rows or `[TERM]` rows and page metadata. JSON uses `topics` or `terms` with
the same fields and normal page and notice keys. Empty results succeed. Topic rows carry
namespace, topic, pages and entries. Sense rows carry namespace, topic, address, name, meaning,
path and declaration line. Follow existing namespace display conventions.

Derive one spelling set per canonical address. Use title, `terms` and body `Equivalent:` for a
standalone page, or heading name, `Terms:` and `Equivalent:` in the entry's own extent.
Use the summary or `Definition:` respectively for meaning. Ignore fences and comments.
Compare whole token sequences using `CAP-SRCH-document-search` §3. A glossary container supplies
no extra sense. Project YAML contributes no definitions. Retain `DOCS_DOCUMENT_INVALID`
warnings for unreadable sources and the usual strict-mode exit. Omit malformed entries with
a source warning when a heading lacks a key or the definition is missing.
Use `DOCS_ID_DUPLICATE` and `DOCS_ENTRY_DUPLICATE` for ambiguous addresses, exit 2.
Check selected addresses against repository-wide document identity before emitting any rows.
Only keys within the same parent can collide. Unselected spellings never expand a query.

### `CAP-DOCS-document-search`

Update scope, summaries, entrypoints and §4. Keep stable rule names on delivery.
Knowledge-only means the explicit set of kinds equals knowledge alone. Unfiltered and mixed
search retain whole-file matching, ties, pinning and project glossary behavior.

1. **Scoped Knowledge reads**: Replaces **Explicit knowledge selection**. WHEN search includes
   `--kind knowledge`, it MUST use `CAP-DOCS-document-lookup#knowledge-reads` throughout, including
   mixed selections, errors and overlays.
2. **Search topic**: IF a supplied `--topic` violates `CAP-DOCS-document-model#knowledge-names` or
   accompanies any selection other than Knowledge alone, THEN search MUST exit 2 with
   `ARGUMENT_INVALID` before ranking.
3. **Address candidates**: WHERE selection is Knowledge-only, search MUST use the same selected
   sense rows as the **Sense lookup** draft of `CAP-DOCS-document-lookup` before expansion and
   ranking, with an exact parent directory filter when a topic is supplied.
4. **Retrieval fields**: Replaces **Fields**. Search MUST use the lexical and dense fields of the
   selected candidate type in the table below.
5. **Independent vocabularies**: WHERE selection is Knowledge-only, search MUST add the alternate
   spellings of an unambiguous selected sense once per original member using the matching policy below.
6. **Address pins**: Replaces **Pinning**. WHEN an original matches a candidate, search MUST pin
   each matching address once under the original matching and ordering policy below.
7. **Combined addresses**: Replaces **Combined results**. Search MUST apply the limit once after
   pins and all remaining ranked results, keeping all rankable pins in the rankings and deduplicating by full
   canonical address for Knowledge-only searches and by path otherwise.
8. **Knowledge hit context**: WHERE selection is Knowledge-only, search MUST return topic,
   canonical address, source section, path, line and short match reason for each hit.

| Candidate | Dense metadata, also lexical | Additional lexical text |
| --- | --- | --- |
| Ordinary whole document, including mixed search | ID and English summary, ID alone when absent | Title, area and body |
| Standalone Knowledge page | English summary and all `when` situations together | Title, terms and body including translations |
| Glossary entry | English name and definition | Entry terms, translations, situations and remaining entry prose |

9. **Project expansion**: Replaces **Glossary expansion**. Search MUST retain the project file
   order, selection, parser, failure, matching, omission and union policy of
   `CAP-DOCS-document-search#glossary-expansion`, with absence of files disabling project additions only.
   On delivery keep the complete current policy text and qualify only the absence clause.

Scope the existing dense exclusions to ordinary whole-document results. Keep the project rules
in `CAP-DOCS-document-search#glossary-expansion` including cluster unions and parser errors.
Clarify that absence of selected YAML means no *project* expansion. For external spellings,
match contiguous token sequences in the same original input. On an identical trigger give the
project cluster priority. If several selected addresses share the trigger, keep it literal for
external matching and show separate topic and address matches. Append otherwise missing spellings
after project additions in address and source order. Never scan additions. Apply
`CAP-DOCS-document-search#separate-expansion` and `CAP-SRCH-document-search` §2 unchanged.
Keep one vote per distinct prepared string and original ordinals in explanations.

Preserve trimmed case-insensitive ID, alias, path and filename pins, excluding shared bundle
anchors. A glossary document match pins its parent as a separate direct result, with no parent
vector or rank. A full fragment pins its canonical entry after parent resolution, including a
parent alias. Match the explicit key exactly. Never pin every sibling because its parent matched.
Order pins by earliest matching member, then path and canonical address. Use null score for pins.
Use `address` as the opaque rank key. A direct parent pin has empty contributions.
Keep the existing `id` as document ID and add `address` for agents following individual hits.

Add `--topic` and the corresponding optional library argument. Extend `[HIT]` and JSON rows
with `address`, `topic`, `section`, `line` and `reason`. For a lexical match, inspect situations,
spellings, summary or definition and body lines of this address only. Prefer a whole token-sequence
match to an original contributing member. Otherwise prefer the most distinct matching words
from one contributing expansion. Break ties by original ordinal, then situation before spelling,
summary or definition and body, then source line. Identify the winning field and line.
A summary-only or definition-only match points to that source, including a frontmatter summary.
For dense mode or a hybrid match without lexical overlap, identify the metadata and its source line without attributing similarity
to an individual situation. Direct pins identify the matched address.
For an entry pin report `id` or `alias` by its matched parent spelling and show the canonical
fragment. Resolve a direct address against the global identity table, returning a result only
inside the selected scope. A missing fragment never pins its parent. With `--explain`, include
the original and expanded strings even for one member, expansion origin (project or address),
ranks and pin reasons. Preserve the existing score format, strict handling and model errors.

## 2. Use case

In `UC-find-the-right-documents` qualify extension 1a's general field description. Add the
Knowledge route for an agent with a symptom. Given two pivot senses, when the agent narrows
by animation and supplies a rewrite, then the selected result opens its exact source and limits.
Resume at the existing reference step. Check invalid topic refusal and a successful empty search.
Preserve 1g and 1h for decision evidence. This CLI work changes no viewer surface.

## 3. Architecture and decisions

`ARCH-05-2-components` assigns generic BM25, embeddings and fusion to devkit-dist.
The documents feature already calls it. Keep that edge, the local model in `ARCH-05-1-containers`
and the deterministic channel and advisory contracts in `ARCH-08-1-agent-output` §§1–3.
The architecture inventory for search, glossary, Knowledge and embeddings adds no requirement
for another component or resource kind. `ADR-namespace-steering-registers` §4 with
`ADR-purpose-grouped-docs` §4 retains project glossary selection and register locations.
`ADR-knowledge-entry-references` §4 retains the address grammar. The field choice is local
and reversible. No ADR changes, new invariant or separate PADR are needed.

## 4. Documentation and development boundaries

Update `docs/reference/development/reference/docs.md` with counts, term and topic arguments, output cases, explicit
address keys and troubleshooting. Include `guides/MIGRATION.md` guidance for callers grouping Knowledge-only
hits by path. Group by `address` to preserve separate entries, or use `docs list knowledge`
for a document inventory. Verify two fragments in one file. Keep existing command syntax.
No author edits, agent instruction changes or new feature edge are needed.

## 5. Before and after

A glossary path occupies at most one ranked slot today. With explicit Knowledge-only selection,
two entries can occupy two slots and each can be opened directly. The project dictionary keeps
its own expansion policy. Default mixed discovery and direct reads keep their existing behavior.

## 6. Responsibility and verification

| Responsibility | Owner and source | Action and evidence |
| --- | --- | --- |
| Domain | `CAP-DOCS-document-model#entry-extent` and `ADR-knowledge-entry-references` §4 retain identity and meaning. | No new lifecycle or identity. Confirm heading edits and parent aliases with AC-02. |
| Design | `CAP-SRCH-document-search` §2 owns fusion. The documents use cases own transient input projection. `DESIGN-document-interactions` covers UX handles only. | No persisted format or shared engine changes. Inspect captured ranking inputs and replay AC-01 and AC-02. |
| Operations | `CAP-DOCS-document-search` §4 and `CAP-DOCS-document-lookup` §4 retain existing input, source and model diagnostics. | No new recovery path. Check missing model, invalid selection, duplicate identity and write monitors under AC-01 through AC-04. |
