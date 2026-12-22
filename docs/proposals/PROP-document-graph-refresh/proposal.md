---
id: PROP-document-graph-refresh
title: Refresh document relationships from Git changes
summary: "Show reviewers which citations changed meaning, even when the referring file stayed untouched. Refresh the local graph from Git changes and verify the staged snapshot without altering the commit."
status: reviewing
created_at: 2026-12-22
target_area: capabilities/documents/
priority: high
size: L
planning_effort: medium
dev_effort: medium
milestone: MS-document-graph
depends_on: [SPEC-document-graph-query]
boundaries:
  owns:
    - docs/capabilities/documents/
    - docs/development/reference/docs.md
    - packages/devkit-docs/
    - docs/designs/
    - docs/capabilities/gate/
    - docs/development/reference/gate.md
    - packages/devkit-agt/src/devkit_agt/features/gate/
    - packages/devkit-agt/tests/
  excludes:
    - scripts/affected_tests.py
    - extensions/devkit-viewer/
    - docs/ux/
task_kind: feature
workflow: sdd-proposal
---

# [PROP-document-graph-refresh] Refresh document relationships from Git changes

## 1. Background & Hypothesis

Deleting a target can break citations in untouched documents. Moving a paragraph can shift every
citation below it without changing a single destination. A reviewer needs to see the broken links first
and inspect the original passages on demand.

`CAP-DOCS-document-model` §3.4 defines the full index load and the per-file parse memo. The graph from
`SPEC-document-graph-query` supplies the clean-build comparison. A local cache can reuse records if the
refresh revisits unchanged sources that cite changed IDs or aliases.

## 2. Technical Spike Questions

- **Q1.** How can the reader validate a baseline across worktrees, branch switches, partially staged edits
  and untracked files? Check snapshot identity and changes to the extractor, schema and resolution settings.
- **Q2.** Can a reverse index of written IDs find all affected sources when an alias changes owners?
  Check both old and new names against a clean build, including ambiguous and newly resolvable names.
- **Q3.** How can the final gate verify the staged graph without reading unstaged bytes? The command runner
  uses the working directory (`packages/devkit-agt/src/devkit_agt/features/gate/usecases/gates/commands.py:120`).
  Compare staged rule execution with an explicit snapshot reader.

## 3. Proposed Design & Impact

### What a reviewer sees

Lead with additions, removals and changes to resolution. Group repeated citations only when the source
document, relation, written target and before-and-after resolution agree. Include the source rule and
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

### Refresh boundary

Keep Markdown authoritative and the graph cache local to each worktree. Use Git changes against a verified
baseline. Include untracked documents in working-tree queries and recheck scope after moves. Fall back to
a clean build when the affected records are uncertain. Publish complete generations atomically.

Keep the full-load contract of `DocumentIndex`. Verify the staged snapshot under `CAP-GATE-commit-gates`
without changing the index or working files. Keep the clean-build comparison in CI. Introduce no new
feature dependency or import from the harness to the document package.

**Scope excluded.** No tracked database, automatic staging, code dependency cache, background service or
change to the ordinary parse memo. The gate checks graph consistency without adding a second link policy.

## 4. Lifecycle & Retirement Criteria

Use small fixtures to check that incremental and clean builds agree on relationships, citation counts,
locations and unresolved reasons. Verify that a reader sees a complete snapshot during interrupted refresh
and that rebuilding after cache deletion restores the same result.
