---
id: PROP-knowledge-documents
title: Organize external knowledge and terminology by topic
summary: "Give reusable external concepts and glossary entries stable references, evidence and limits alongside raw materials."
status: draft
created_at: 2026-12-28
target_area: behavior/capabilities/documents/
priority: high
size: L
planning_effort: medium
dev_effort: medium
milestone: MS-external-knowledge
boundaries:
  owns:
    - docs/behavior/capabilities/documents/
    - docs/behavior/capabilities/governance/
    - packages/devkit-docs/
  excludes:
    - packages/devkit-dist/src/devkit_dist/features/search/
    - packages/devkit-development/
task_kind: feature
workflow: sdd-proposal
---

# [PROP-knowledge-documents] Organize external knowledge and terminology by topic

**Purpose.** Agents need a consistent way to curate external terms, methods and patterns by topic.
A collection that requires keeping a separate index up to date would miss the goal.
Assumed: Readers need to trace each claim to its source and tell where the evidence ends.

## 1. Background & Hypothesis

Materials preserve free-form evidence (`CAP-GOV-spec-rules`, lines 88–90).
Background topics have no IDs and appear by summary in the agent context
(`CAP-DOCS-document-model`, lines 124–133). An author explaining *pivot* in character placement
and equipment rotation needs independently citable meanings. A topic glossary can hold the short
definitions while a longer explanation can carry diagrams, examples and competing sources.

## 2. Technical Spike Questions

- How can an entry keep its fragment when an author edits its display heading?
  Compare explicit entry anchors with stable heading keys and exercise a promotion to a full page.
- Which lookup path preserves global reference checks without writing a parse memo?
  Check the supplied-reader option in `CAP-DOCS-document-model`, lines 563–584, against
  `ADR-document-system` before changing the default loader contract.

## 3. Proposed Design & Impact

### Give each meaning one home

Introduce the supporting document kind `knowledge` in `docs/reference/knowledge/<topic>/` and
`docs/packages/<name>/reference/knowledge/<topic>/`. Use repository-wide `KN-<slug>` IDs.
Follow `CAP-DOCS-namespaces`, lines 81–90, for scoped listing and global identity.
Keep collected files in materials. Cite a project definition or adoption decision at its owner
under `CAP-DOCS-documentation-ownership#unique-authority`.

Provide a common template with English-only frontmatter. Use `title` for the primary name,
`terms` for other expressions, `summary` for meaning, `when` for situations, and `related` for
links to other knowledge. Reserve `aliases` for document identity. For example, a sample page
in a fixture containing both linked concepts could start with this metadata.

```yaml
---
id: KN-sprite-trim-offset
type: concept
title: Sprite Trim Offset
summary: "The displacement from the original canvas origin to the trimmed frame origin."
terms: [Trim Offset]
when: ["Character feet shift after trimming transparent margins."]
related: [KN-sprite-pivot]
---
```

Tailor the body to the question a reader needs to answer.

| Type | Detail to supply |
| --- | --- |
| `concept` | Definition and distinctions from similar terms |
| `method` | Inputs, steps, outputs and a way to check the result |
| `pattern` | Problem, conditions, solution, tradeoffs and failure cases |
| `standard` | Issuing body, version, applicable clauses and scope |
| `case` | Observations from an implementation and limits on generalization |

For each claim, identify the source passage by material ID and section or by original URL
and locator. Include the checked date and applicable version or revision. Explain the scope
of the evidence. For example, a placement calculation assuming unrotated frames and a
top-left origin leaves other coordinate conventions open. Preserve conflicting observations.

### Keep short definitions addressable

Allow one optional `glossary.md` of type `glossary` per topic. Each entry has a stable
fragment, a heading, alternate expressions, a short definition and a source with its limits.
Keep multilingual equivalents in the body. A glossary entry and a full page can share a term
when they describe different senses. Promote a growing entry by moving its explanation to
one page and repairing incoming references in the same change. Avoid a second definition
or a manually maintained list of pages.

### Read and check the source directly

Extend `CAP-DOCS-document-lookup` with `devkit docs list knowledge --topic animation`.
Let `show`, `resolve` and `refs` address pages and individual entries such as
`devkit docs show KN-animation-glossary#pivot`. Build lookup data in memory from current
sources. Knowledge reads leave no generated catalog, search index or persistent parse memo.
Check identity collisions, missing local targets, malformed entries and required evidence
at authoring time. Keep semantic review of a claim with the reader.

## Non-Goals

- Ranking, term browsing, query expansion and agent collection workflows.
- Bulk migration of materials or changes to project terminology and decision authority.

## Acceptance Criteria

### [AC-01] Distinguish two senses of a term

Given separate animation and equipment glossaries, resolve each *pivot* fragment to its
own definition and evidence. Listing by topic selects the expected glossary. A duplicate
document ID across namespaces or duplicate fragment in one document reports both locations.

### [AC-02] Separate English metadata from local vocabulary

Check both templates with a translated term in the body. Moving that term into frontmatter
violates the English-only contract. During Planning, distinguish detectable structural errors
from language judgments that require review. Verify a source passage and its limit for each
sample claim without modifying the raw source or project glossary.

### [AC-03] Promote a definition without losing references

Move a short definition into its own page. Verify the repaired incoming links with `refs`
and open the page by ID after a topic move. Repeat lookup with and without a pre-existing
parse memo. The results reflect the edit and the filesystem shows no index or memo writes.

## 4. Lifecycle & Retirement Criteria

During Planning, test the templates against a brief definition and a longer sourced example.
Resolve the anchor and memo questions before handoff. On delivery, carry the document model,
lookup and validation contracts into the owning capabilities. If the proposal is dropped,
leave the original materials and project definitions in place.
