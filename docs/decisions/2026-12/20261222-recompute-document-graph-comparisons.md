---
id: ADR-recompute-document-graph-comparisons
title: Recompute document graph comparisons
summary: For citation review between Git snapshots, we project both captured inputs on every run, to keep one code path and no stored state, accepting repeated edge extraction.
proposal: SPEC-compact-document-graph-cli
supersedes: [ADR-document-graph-refresh]
status: accepted
created_at: 2026-12-22
---

# [ADR-recompute-document-graph-comparisons] Recompute document graph comparisons

## 1. Context & Problem Statement

`docs graph changes` can reuse a saved HEAD projection and reprojects only affected sources. Measurements in
`MAT-graph-cli-code-sweep` show no gain: loading the 9.8 MB baseline takes 187 ms, and projecting HEAD again takes 75 ms.
Incremental projection saves about 68 ms of a command that takes 1.2 s, less than the run-to-run noise.
Reuse also needs publication rules, a storage format and a `--check` mode that compares the reused result with a clean
one. That mode reports defects of devkit, never of the reader's documents.

## 2. Decision Drivers

- Keep one resolver and one projection path for lookups and comparisons.
- Retire state and options whose cost exceeds their measured benefit.
- Keep the option to add reuse later without a contract that consumers depend on.

## 3. Considered Options

- **Keep the baseline and the check** retains the accepted design and its upkeep without a measured saving.
- **Remove only the saved baseline** drops storage and `--refresh`. It keeps incremental projection and the check that
  exists to verify it.
- **Project both inputs on every run (selected)** removes the storage, reuse and check together and repeats extraction of
  unchanged citations.

## 4. Decision Outcome

We project both captured inputs in full, because reuse adds state and a second path without a measurable saving.

- Each comparison resolves identity through a fresh Markdown index. → `CAP-DOCS-document-model#graph-projection` (MUST).
- A changed target also affects incoming citations in untouched files. → `CAP-DOCS-document-model#incoming-citations` (MUST).
- A comparison writes no file and stores no graph. → `CAP-DOCS-document-lookup` the **Read-only comparison** draft (MUST).
- Equivalence with a clean build needs no command, because every comparison is a clean build.

Supersedes in part `ADR-document-graph-refresh`: every decision it holds, namely the reused HEAD baseline, its publication by explicit refresh, the incremental verification, the fresh index per comparison and the effect of a changed target on untouched files.

The last two continue unchanged as the first two clauses above. The earlier decision becomes `superseded` after handoff.

## 5. Consequences

- A comparison costs about the same time as before and needs no cache recovery.
- `--refresh` and `--check` disappear before their first release.
- Reconsider reuse if projection takes a measurable share of a comparison on a larger repository. Measure the whole
  command, not the projection alone.

## 6. Confirmation

Changes tests compare clean, edited, staged and unborn inputs with the expectations written for the reused projection.
A test asserts that a comparison leaves the worktree, the index and `.devkit/transient/` unchanged.
