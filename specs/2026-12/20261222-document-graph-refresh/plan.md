---
id: PLAN-document-graph-refresh
spec: SPEC-document-graph-refresh
---


# Technical Plan: `SPEC-document-graph-refresh` Refresh document relationships from Git changes

## 1. Constitution & Invariant Review

No conflict. `ADR-document-graph-refresh` extends `ADR-document-graph-projection`.
The existing documents feature owns projection in `ARCH-05-2-components`. Searches for graph, snapshot and commit
index found no additional structural constraint on local graph reads. The existing rules edge supplies index selection.

## 2. Architecture Overview & Impact

US-1 uses the documents CLI and services. US-2 uses repositories and the same use case.
`CAP-DOCS-document-model` owns reuse and publication, `CAP-DOCS-document-lookup` owns comparison order,
failure and paging guarantees and `CAP-HARN-command-mount` lists the command. Reconcile the blueprint targets
and package README. Existing ID and alias semantics remain unchanged in DocumentIndex. Operations remain local
to the command with retry guidance in the docs and gate references. No new service or gate setting.

## 3. Component & Interface Design

```text
graph changes [--staged] [--refresh | --check | --detail HANDLE]
              [--history] [--namespace NAME] [--offset N] [--limit N] [--format text|json]
CLI -> GraphChangesUseCase -> capture pair -> index each -> project -> group -> validate -> page
```

Use existing Graph, View and GraphResult types and the output boundary from `ARCH-08-1-agent-output`.
Return both identities, the selected view, groups or occurrences and paging metadata.
AC-01 captures UTF-8 files and settings in memory. AC-02 keys a full HEAD projection by capture identity.
AC-03 uses new and old written names and reprojects replacements on changes. AC-04 matches multisets per
physical source, rule and fragment, first by occurrence for untouched sources. AC-05 repeats the complete build
without reuse before paging and compares both projections, notices and changes.


#### What a reviewer sees

Lead with additions, removals and changes to resolution. Group repeated citations only when the physical source
and both sides' relation, written target and resolution agree. Include the source rule and
target fragment in the grouping key when present. Show changes in alias spelling even if the canonical
ID stays the same. Keep location-only moves separate.

In a fixture, stage deletion of `CAP-DOCS-document-model` and restore it only in the working tree.
For the three body citations in `ADR-bare-planned-markers` (lines 69, 72 and 75 at `f36baa50c`),
one illustrative row compares HEAD with the index.

| Source | Written target | Resolution | Citations |
| --- | --- | --- | ---: |
| `ADR-bare-planned-markers` | `CAP-DOCS-document-model` | Resolved → missing | 3 |

Expanding the row reveals each source field and location. Comparing HEAD with the working tree shows
no change to these citations. Check each result against a clean build of its own inputs.

#### Component contracts

1. **Compare one pair at a time.** Extend the existing command group with
   `devkit docs graph changes [--staged] [--detail HANDLE]`, plus `--refresh` or `--check` as
   mutually exclusive modes. Compare HEAD to working files by default or HEAD to the commit index.
   Identify both inputs in the result. Use the graph's view, paging and output conventions.
   The read and detail modes never publish data. Only an explicit `--refresh` may store a baseline.
2. **Pin all inputs.** At the Git top level, capture HEAD once (empty tree for an unborn branch).
   Use regular blobs from that tree and from the selected index for staged data, including
   `.devkit/config.toml`. Honor the commit index via `devkit_agt.features.rules.commit_index`.
   Use a read-only listing of stage-zero entries and their object IDs. Reject conflicts or entries
   without committable content. Never run `write-tree` on a user's index, which can update its cache.
   Apply the ordinary walk's membership rules to HEAD, index and worktree before supplying paths.
   Skip hidden files and directories, symlinks, remark stores and excluded document filenames.
   Include eligible untracked working files. During capture and revalidation, fail on enumeration,
   metadata or content read errors, even if both passes fail identically. Keep ordinary walks unchanged.
   Use the same captured text for indexing and projection, including replacements. Verify each manifest
   again before returning or publishing. On a concurrent change, refuse with a retry action.
   Distinguish a missing input from a failed Git read. Neither Git failure nor malformed settings
   permit substituting local files.
3. **Reuse edges only.** Build both full indexes with supplied readers and the existing memo policy.
   Use one complete, unfiltered HEAD projection as the reusable baseline. A cold run builds it in
   memory. Explicit refresh stores only this baseline so uncommitted passages stay out of the cache.
   Compute the target from the baseline in memory on every comparison. This repeats projection of
   edits since HEAD but avoids managing generations for every combination of partially staged changes.
   See `ADR-document-graph-refresh` and `MAT-document-graph-refresh`.
4. **Find affected sources.** Compare HEAD's Git entries with the selected manifest, reconciling
   changed paths with actual contents, file membership and computed nodes in both indexes. Treat a
   move as removal plus addition. Reproject added or changed sources and drop removed ones. Include
   old and new IDs and aliases of every changed document, even on a rule-only edit. Select unchanged
   sources by their written names, including unresolved ones. Recompute supersession sources on any
   change because statement matching and whole replacement can depend on a third name. If configuration,
   derived history or namespace changes, rebuild the complete target. Use the same fallback whenever
   this set is uncertain. Apply view filters last on each side. A filtered target drops the edge
   and never produces a missing-target error. Require a named namespace to exist on both sides.
   Use the default all-namespace comparison across changes to the registry.
5. **Explain changes without guessing identity.** Compare multisets per physical source (path and ID),
   source rule and fragment. For unchanged sources match authored occurrences by field, span and
   spelling before considering derived relations. Keep both relations in the transition. For edited
   sources cancel identical evidence first, then pair equal semantic records in source order.
   A different field or locator alone is a move. Include target path and ID,
   relation, document and rule errors, proposal flag, scope and replacement text in semantic comparison.
   Pair remaining same-spelling occurrences in order to expose resolution changes. For a unique
   remaining before/after pair show both spellings. Otherwise report removals and additions.
   Group only equal transitions and retain all unmatched occurrences. Order changes that lose
   resolution first, then other semantic changes, then moves, with ties by source, relation and
   before/after key. Bind detail handles to both inputs, view and evidence. Reject stale handles.
6. **Verify by explicit request.** `devkit docs graph changes --staged --check` fits the existing
   `verify-commands` list. Run the incremental comparison and fresh projections of the same captures
   without reading the graph cache or publishing. Compare all nodes, occurrences, notices and
   grouped output before limits. Refuse a mismatch or unverifiable snapshot with exit 2 and a
   diagnostic identifying the side and remedy. A missing link alone is report data. Keep the existing
   rules responsible for link policy. Leave default gate settings and harness code unchanged.


## 4. Storage & State Management

DESIGN-document-graph-refresh owns the encoding, validation, manifest, hashes and handle derivation.
Use one replaceable JSON file in transient storage. No migration. Keep the existing parse memo read-only.

## 5. Error Handling & Edge Cases

Use existing argument and settings errors, plus explicit capture and disagreement advisories with retry or
repair actions. Revalidate before output and replacement. Unsafe storage disables reuse. Reject detail with
check or refresh to keep evidence reads free of side effects.

## 6. Verification & Test Plan

Run the tasks' focused pytest fixtures and the full native lint, type, sync, rules and affected checks including
E2E. Repeat CI rules on committed HEAD. Use a clean projection from this revision as the paired baseline.

Use the same revision with edge reuse disabled as the clean oracle. Run small Git fixtures in the
existing package tests and CI. Compare cold, warm and missing-cache results, including complete
evidence and deterministic paged bytes. Exercise the staged deletion above, a temporary commit
index, mixed edits to config and supersession text, untracked documents, branch and worktree changes,
duplicate names, alias transfer, rule removal, scope moves and historical bundles. Count which
sources were reprojected in a focused edit fixture to prove an unaffected source was reused.
Test interruption before replace, competing readers, corrupt or unsafe storage, extractor changes
and stale detail handles. Confirm the index bytes, memo and working files remain unchanged by checks.
Test capture independently of clean projection. Deny access to a directory throughout both walks
and require exit 2 with no report or publication. Track a hidden Markdown target and verify that
neither comparison shows a change on a clean checkout. Delete the auxiliary target from the
existing prerequisite fixture. Expect one resolved-to-missing transition from `REFERENCES` to
`DEPENDS_ON` for its unchanged citation, ahead of ordinary additions and removals.
The graph remains disposable when its cache is unavailable. No timing threshold applies.
