---
id: PROP-document-graph-refresh-target
title: Living Spec targets for document-graph-refresh
status: draft
proposal: PROP-document-graph-refresh
created_at: 2026-12-22
targets:
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
  - file: docs/capabilities/documents/CAP-DOCS-document-lookup.md
  - file: docs/capabilities/harness/CAP-HARN-command-mount.md
  - file: docs/decisions/2026-12/20261222-document-graph-refresh.md
  - file: docs/development/reference/docs.md
  - file: docs/development/reference/gate.md
  - file: docs/designs/documents/DESIGN-document-graph-refresh/design.md
---

# [Blueprint] PROP-document-graph-refresh — Refresh document relationships from Git changes

## 1. System Capabilities Plan

### `CAP-DOCS-document-model` §3.4 — additions

1. **Graph snapshot equivalence**: WHEN refreshing a projection, the reader MUST produce the same ordered nodes, relationships, citation evidence and unresolved reasons as a clean projection of the selected inputs.
2. **Incoming citations**: WHEN a document, rule or alias changes, the reader MUST revisit affected references in unchanged sources, including previously unresolved names.
3. **Invalid graph baseline**: IF the graph baseline fails validation against its input manifest, settings, schema or extractor, THEN the reader MUST rebuild from the captured inputs.
4. **Graph publication**: WHEN an explicit refresh saves projection data, the writer MUST publish a complete generation atomically in the worktree's ignored transient storage.
5. **Graph cache independence**: IF safe cache access is unavailable, THEN the reader MUST compute the comparison in memory.

### `CAP-DOCS-document-lookup` §3.10 — additions

1. **Change inputs**: The change report MUST compare HEAD with the working tree including eligible untracked documents by default or with the selected commit index under `--staged`.
2. **Snapshot isolation**: Each projection MUST read every document, replacement statement and document setting from its own captured input.
3. **Snapshot refusal**: IF capture or revalidation cannot list or read an input or detects a changed snapshot, THEN the command MUST exit 2 without a report or publication.
4. **Read isolation**: The command MUST leave files and Git state unchanged except for explicit `--refresh` publication of the optional HEAD baseline.
5. **Relationship changes**: The report MUST order losses of resolution before other semantic changes and list location-only moves last.
6. **Repeated citations**: The report MUST count each distinct transition by physical source, source rule, fragment and both sides' relation, spelling, endpoint, resolution and supersession semantics.
7. **Snapshot citation detail**: WHEN expanding a transition, the report MUST page each contributing occurrence in source order with the field and locator on each applicable side.
8. **Change evidence**: IF either input, view or group evidence changes, THEN the report MUST reject the detail handle with exit 2.
9. **Projection check**: WHEN `--check` runs, the command MUST verify the complete incremental result against clean projections of the same inputs before filtering or paging.
10. **Projection disagreement**: IF verification finds a difference, THEN the command MUST exit 2 identifying the affected side.
11. **Change report budget**: The report MUST page changes and detail within the existing graph limits, retaining a usable handle or source locator for an oversized record.
12. **Comparison membership**: The reader MUST apply the ordinary document walk's eligibility rules to every compared input, including exclusion of hidden Markdown files.
13. **Change pairing**: WHEN an unchanged citation changes its derived relation, the report MUST show both relations in a single transition.
14. **Comparison namespace**: IF the selected namespace is unknown on either side, THEN the report MUST reject the request with `ARGUMENT_INVALID`.

Add the changes subcommand to the command catalog in `CAP-HARN-command-mount` §4.2.
Extend the lookup interface table with `docs graph changes`, modes, selection, paging, text and JSON fields,
omission behavior, diagnostic codes and retry actions. Use the graph CLI and use cases as entrypoints.
This comparison runs without the optional query engine. Leave the existing query interface intact.

## 2. Use Cases Plan

`UC-find-the-right-documents` describes discovery before editing. Its steps and guarantees remain
valid. Put the staged deletion walkthrough in the command reference for reviewers after editing.

## 3. Architecture & Decision Impact

Promote `PADR-document-graph-refresh` at handoff and replace draft traces in Development.
`ADR-document-graph-projection` and `ADR-document-system` still govern projection and indexing.
`ARCH-05-1-containers` and `ARCH-05-2-components` already assign graph projection to documents.
The existing rules dependency exposes the commit-index selector. `ARCH-03-context` includes local
Git snapshots and `ARCH-06-runtime-view` keeps the same gate sequence. No structural change.

## 4. Development Conventions & Governance

Update `docs/development/reference/docs.md` and the package README with comparison examples,
output and recovery. In `docs/development/reference/gate.md` show the optional staged command
and distinguish mismatch from unresolved references. `CAP-GATE-commit-gates` already delegates
snapshot interpretation to the configured command. Leave its rules and default settings intact.
Follow `ARCH-08-1-agent-output`, `CAP-ADV-agent-advisory-protocol` and `CAP-CLI-agent-cli-toolkit`.

## 5. System Before & After Comparison

A single traversal reports three body references. In the deletion fixture the staged comparison
groups three losses of resolution while the working-tree comparison shows none. Moving those lines
alone yields only moves. Changing an alias owner redirects an untouched source.

## 6. Formal Responsibility Impact and Maintenance

- **Domain.** `CAP-DOCS-document-model` retains identity and alias precedence. The comparison
  uses existing graph records. Verify alias collisions and missing fragments against clean lookups.
- **Design.** Create DESIGN-document-graph-refresh under documents. Its datasheet describes
  the transient file, encoding, schema, ordered manifest, identity and integrity checks, records and
  one generation example. Explain affected-source selection, grouping and recovery. Recheck the
  interruption fixture after publication or serialization changes.
- **Operations.** Command diagnostics and the reference own local recovery. Verify a corrupt cache
  rebuilds and a changed snapshot requests a retry. No external service or escalation route changes.
