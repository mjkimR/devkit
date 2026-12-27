---
id: ADR-document-graph-comparisons
title: "Project and compare document references on demand"
summary: "For reference review, we project Markdown afresh for each input and retain individual citations to explain each hop, accepting repeated extraction instead of maintaining a stored graph."
status: accepted
created_at: 2026-12-27
aliases:
  - ADR-document-graph-projection
  - ADR-document-graph-refresh
  - ADR-recompute-document-graph-comparisons
---

# [ADR-document-graph-comparisons] Project and compare document references on demand

## 1. Context & Problem Statement

An agent can follow a reference with `devkit docs refs`. If it joins two such listings by document
ID, it loses which rule, field or repeated mention justified each hop. A second parser could attach
those details, but it would also have to reproduce the alias and exclusion rules in
`CAP-DOCS-document-model` §§3.3–3.5.

A citation can break when another file changes. A stored graph alone cannot tell whether a target
still exists. Every invocation needs the current index to resolve identity.

Reusing a HEAD projection would let comparisons rebuild only affected sources. Measurements in
`MAT-graph-cli-code-sweep` show no gain: loading the 9.8 MB baseline takes 187 ms, and projecting HEAD again takes 75 ms.
Incremental projection saves about 68 ms of a command that takes 1.2 s, less than the run-to-run noise.
Reuse also needs publication rules, a storage format and a `--check` mode that compares the reused result with a clean
one. That mode reports defects of devkit, never of the reader's documents.

## 2. Decision Drivers

- Explain each path with the exact passages a reviewer can open.
- Keep reference resolution consistent with ordinary lookups as documents change.
- Let an agent ask its own bounded Cypher questions while keeping ordinary installs independent of the engine.

- Preserve the same resolver for interactive queries and change review.
- Reuse unaffected work without recording uncommitted passages.
- Let a reviewer reproduce the staged result independently of working edits.

- Keep one resolver and one projection path for lookups and comparisons.
- Retire state and options whose cost exceeds their measured benefit.
- Keep the option to add reuse later without a contract that consumers depend on.

## 3. Considered Options

### Project indexed citations into a disposable graph (ADR-document-graph-projection)

- **Join existing summaries** needs little code but cannot recover separate citations from counts.
- **Parse Markdown for a standalone graph** can expose occurrence edges directly but would maintain
  two sets of decisions about references and aliases.
- **Project indexed occurrences into an optional embedded graph** (selected) adds a projection and
  query checks. It keeps a single resolver and makes the database disposable.

### Reuse citation edges across verified Git snapshots (ADR-document-graph-refresh)

- **Project both sides from scratch** provides the verification oracle but repeats all edge extraction.
- **Retain a mutable graph per input** saves repeated work on edited files at the cost of managing
  partially staged and unpublished content across commands.
- **Reuse a verified HEAD projection (retired)** retains one disposable generation and recomputes
  affected sources against the selected index.

### Recompute document graph comparisons (ADR-recompute-document-graph-comparisons)

- **Keep the baseline and the check** retains the accepted design and its upkeep without a measured saving.
- **Remove only the saved baseline** drops storage and `--refresh`. It keeps incremental projection and the check that
  exists to verify it.
- **Project both inputs on every run (selected)** removes the storage, reuse and check together and repeats
  extraction of
  unchanged citations.

## 4. Decision Outcome

### Graph projection

- Use an on-demand projection of the document index. Group its edges for review and expose individual edges to
  read-only Cypher. This keeps joins possible without losing source evidence. (ADR-document-graph-projection)
- Markdown remains authoritative and a clean projection uses the document index for identity.
  (ADR-document-graph-projection) → `CAP-DOCS-document-model#graph-projection`
- Every grouped hop can be expanded to its source citations. (ADR-document-graph-projection) →
  `CAP-DOCS-document-lookup#citation-detail`
- The query interface admits a bounded read-only subset of Cypher. (ADR-document-graph-projection) →
  `CAP-DOCS-document-lookup#read-only-query`
- Ordinary lookups work independently of the graph dependency. (ADR-document-graph-projection) →
  `CAP-DOCS-document-lookup#optional-engine`
- Graph namespace filters select a view after repository-wide resolution. (ADR-document-graph-projection) →
  `CAP-DOCS-document-lookup#namespaces-ignored-for-identity`

### Snapshot comparisons

- We project both captured inputs in full, because reuse adds state and a second path without a measurable
  saving. (ADR-recompute-document-graph-comparisons)
- Each comparison resolves identity through a fresh Markdown index. (ADR-recompute-document-graph-comparisons) →
  `CAP-DOCS-document-model#graph-projection`
- A changed target also affects incoming citations in untouched files.
  (ADR-recompute-document-graph-comparisons) → `CAP-DOCS-document-model#incoming-citations`
- A comparison writes no file and stores no graph. (ADR-recompute-document-graph-comparisons) →
  `CAP-DOCS-document-lookup#read-isolation`
- Equivalence with a clean build needs no command, because every comparison is a clean build.
  (ADR-recompute-document-graph-comparisons)

## 5. Consequences

- A replacement engine can rebuild from Markdown. It has to pass the same query and evidence fixtures.
- Rebuilding costs work on each invocation. A retained index would need an explicit freshness contract.
- Evaluate GraphQLite first using the duplicate-edge and read-only cases in `MAT-document-graph-engines`.
  An engine failing the platform or isolation checks cannot ship under this decision.

Every invocation reads both sets of inputs. A saved generation can become useless when HEAD changes. Deleting it
would lose no authored facts. Cypher reads build their own disposable projection.

- A comparison costs about the same time as before and needs no cache recovery.
- `--refresh` and `--check` disappear before their first release.
- Reconsider reuse if projection takes a measurable share of a comparison on a larger repository. Measure the whole
  command, not the projection alone.

## 6. Confirmation

Compare one-hop totals and replacement statements with both modes of `docs refs`.
Check duplicate occurrences, failed queries, bounded execution and an installation without the extra.
Comparison tests compare clean, edited, staged and unborn inputs with the expectations written for the reused projection.
A test asserts that a comparison leaves the worktree, the index and `.devkit/transient/` unchanged.
