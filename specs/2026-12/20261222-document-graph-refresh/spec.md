---
id: SPEC-document-graph-refresh
title: Refresh document relationships from Git changes
summary: Show reviewers which citations changed meaning, even when the referring file stayed untouched. Refresh the local graph from Git changes and verify the staged snapshot without altering the commit.
status: in-progress
created: 2026-12-22
depends_on:
  - SPEC-document-graph-query
related_capabilities: [CAP-DOCS-document-model, CAP-DOCS-document-lookup, CAP-HARN-command-mount]
related_usecases: []
workflow: sdd-spec-feature
---


# [SPEC-document-graph-refresh] Refresh document relationships from Git changes

## 1. Problem Statement & Motivation

Handed off from proposal PROP-document-graph-refresh on 2026-12-22.
- **Preserved Materials**: `docs/materials/2026-12/20261222-document-graph-refresh`
- Target Docs Blueprint: `PROP-document-graph-refresh-target` (Living Spec targets for this plan and reconcile.md)

### 1. Background & Hypothesis

Deleting a target can break citations in untouched documents. Moving a paragraph can shift every
citation below it without changing a single destination. A reviewer needs to see the broken links first
and inspect the original passages on demand.

`CAP-DOCS-document-model` §3.4 defines the full index load and the per-file parse memo. The graph from
`SPEC-document-graph-query` supplies the clean-build comparison. The refresh reuses records only after
revisiting unchanged sources that cite changed IDs or aliases.

## 2. User Stories

- **US-1** As a reviewer I can compare the staged or working citations and expand each group to locate a broken link.
- **US-2** As a developer I can reuse committed edges safely and check the comparison against a clean build.

## 3. Non-Goals

**Scope Excluded** New feature dependencies, staging, default gate changes, code graphs, structured content traversal,
query changes, persistent Cypher, tracked stores, viewer changes, GraphQL, services and changes to the parse memo.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Pin eligible files
- **Given** HEAD, possibly unborn, and a working tree or commit index with independent settings
- **When** capturing and validating the selected pair
- **Then** include only ordinary candidates, including untracked working files and excluding hidden files, or exit 2 without publication or report on read errors, instability or conflicts. Leave index bytes and authored files untouched.

### [AC-02] Reuse safely
- **Given** a cold, warm, invalid or unsafe cache
- **When** comparing the same inputs
- **Then** produce identical report bytes. Only explicit refresh may atomically save a complete HEAD baseline in ignored storage. Interrupted replacement leaves the old generation intact.

### [AC-03] Recompute incoming edges
- **Given** changed declarations, settings, rules, history or replacements
- **When** rebuilding from HEAD
- **Then** match the clean graph including unresolved names and untouched sources. Reuse at least one unrelated source in a narrow edit. Reject a namespace absent on either side with ARGUMENT_INVALID and exit 2.

### [AC-04] Explain changes
- **Given** repeated citations, a removed auxiliary prerequisite and moved evidence
- **When** grouping and expanding changes
- **Then** show one REFERENCES to DEPENDS_ON loss for the unchanged prerequisite before ordinary edits, moves last and every occurrence in detail. Page at 1–500 records within 65536 bytes and refuse stale handles with ARGUMENT_INVALID and exit 2.

### [AC-05] Verify before paging
- **Given** three untouched body citations to a target deleted only in the selected index
- **When** running `devkit docs graph changes --staged --check`
- **Then** exit 0 with a group of three losses absent from working comparison. Compare complete projections and groups without graph cache access or memo writes. On disagreement exit 2 with the affected side and remedy.
