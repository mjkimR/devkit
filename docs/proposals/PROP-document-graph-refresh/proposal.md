---
id: PROP-document-graph-refresh
title: Refresh document relationships from Git changes
summary: "Refresh document relationships from changed inputs. Verify the staged result against a clean build of the same snapshot without altering the commit."
status: draft
created_at: 2026-12-22
target_area: capabilities/documents/
priority: high
size: L
planning_effort: medium
dev_effort: medium
milestone: MS-document-graph
depends_on: [PROP-document-graph-query]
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

An agent needs to know which relationships changed in a commit even when a referring document did not
change. Removing a target leaves each written citation in place. Its resolution changes.

`CAP-DOCS-document-model` §3.4 defines the full index load and the per-file parse memo. The graph from
`PROP-document-graph-query` supplies the clean-build comparison. A separate local graph cache could reuse
unchanged records between commands. Git can narrow the inputs if the refresh also revisits references to
changed identities.

## 2. Technical Spike Questions

- **Q1.** Which worktree, tree or index identity proves that a cached baseline matches the requested input?
  Test partially staged edits, new untracked files, branch switches and independent worktrees.
- **Q2.** In the deletion example below, can the reader reuse unchanged records and still find every
  citation whose destination disappeared? Inspect the affected records once against a clean build.
- **Q3.** How can the final gate verify the staged graph without reading unstaged bytes? The command runner
  uses the working directory (`packages/devkit-agt/src/devkit_agt/features/gate/usecases/gates/commands.py:16`).
  Compare staged rule execution with an explicit snapshot reader.

## 3. Proposed Design & Impact

Keep Markdown authoritative. Cache the inputs and relationships per snapshot and worktree under local
transient storage. Preserve the full-load contract of `DocumentIndex`. For the graph, use Git changes only
against a known baseline. Include additions outside Git when querying the working tree. Rebuild when the
baseline, extractor, schema or resolution settings cannot be validated.

Replace the changed files' occurrences. Use a reverse index of written IDs to re-resolve both old and new
names, including aliases, ambiguous names and targets that become available. Re-evaluate scope after a move.
Publish a complete generation atomically. Compare two selected snapshots by added, removed and retargeted
relationships with source evidence. Expose location-only moves separately.

For example, stage a target deletion but restore the file only in the working tree. The staged graph
should report the unchanged inbound citations as unresolved. The working graph should resolve them.
Compare each to a clean build of its own inputs. Verify that the Git index and working files remain intact.

Use the existing staged verification boundary under `CAP-GATE-commit-gates` for a reproducible check.
Keep the full rebuild comparison in CI. Test an interrupted update and a viewer reading during refresh.
Avoid a dependency from the harness to the document package. Introduce no new feature dependency.

**Scope excluded.** No tracked database, automatic staging, code dependency cache, background service or
change to the ordinary parse memo. The gate checks graph consistency without adding a second link policy.

## 4. Lifecycle & Retirement Criteria

Require identical normalized relationships, occurrence locations and unresolved reasons for incremental
and clean builds across the mutation cases. Verify that deleting the cache restores the same result.
Fall back to a full build whenever the reader cannot establish which records need refreshing.
