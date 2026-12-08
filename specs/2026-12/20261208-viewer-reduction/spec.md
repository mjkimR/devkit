---
id: SPEC-viewer-reduction
title: Reduce the viewer to single-file reading
status: planned
created: 2026-12-08
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-viewer-reduction] viewer-reduction

## 1. Problem Statement & Motivation

The Living Spec viewer (`devkit-viewer`) grew from a repository file reader into a document-aggregation layer: a
client-side index of every Markdown body under `docs/` and `specs/`, a Dashboard of milestones, proposals and
feedback, a Roadmap, a Living Spec book with search, Proposals and Specs lists, decision-supersession and
formal-reference panels built from that index, and a Planning overlay that reads `proposal.md` from other
`plan-<slug>` worktrees and branches through git. The owner does not use the aggregation layer; it is most of the
viewer's code (about 4.5k lines of frontend source and 3.6k of tests, plus about 420 lines of backend source) and
most of its capability rules, and agents already read the same documents through `devkit docs`.

Agreed intent (user, option "B. medium"): keep the viewer as a reader of one file at a time, and remove every
feature that collects documents across the repository.

### Decisions (Do not re-ask; decided by: user)

1. **Kept**: `devkit viewer serve` (registration, `--repo`/`--scan`, loopback binding, the `[VIEWER: ...]` line);
   the HTTP server and its security checks; `/api/repos`, `/info`, `/tree`, `/blob` on the working tree; the Files
   tab (file tree, single-document render with frontmatter header, raw view, breadcrumbs, Mermaid with fullscreen,
   theme toggle); the Read tab showing the pre-generated `handbook/<lang>/` snapshot as it does today; the
   supporting-file reader for relative-linked files (Markdown, Mermaid, CSV, images) and its rules
   (`#supporting-reads`, `#bytes-and-formats`, `#image-bounds`, `#unavailable-files`, and the others of that group
   that need no index).
2. **Removed**: the document index (`scanDocuments`/`indexDocuments` and what only it uses; keep `parseBlob`,
   `renderDocument`, `resolvePath` and anything the kept features use); the Dashboard tab and `/dashboard-list`;
   the Roadmap tab; the Planning overlay (`planning.py`, `/planning-proposals`, the `source=` parameter, its errors,
   `api/planning.ts`); the Living Spec book, its chapter grouping and search; the Proposals and Specs tabs; the
   decision-supersession panel; the formal-references panel; `recursive=true` on `/tree` if nothing kept uses it;
   the 30-second cache where nothing kept needs it. The page opens on the Files tab (or Read when a handbook
   exists — the developer picks the simpler and documents it).
3. **Living Spec follows the code, retired without shims**: rewrite `CAP-VIEW-repository-viewer` to the kept
   behavior, retiring the rule IDs of removed features per the document model's retirement rules; remove or retire
   the use cases and UX documents that only describe removed features (`UC-read-decision-supersession`,
   `UC-read-formal-document`, `UX-decision-supersession`, `UX-view-decision`, `UX-formal-document-relations`,
   `UX-browse-formal-documents`; `UX-read-supporting-artifact` stays); record the reversal in a new ADR that
   supersedes `ADR-viewer-indexed-decision-supersession`, `ADR-viewer-namespace-roadmap-discovery` and, in part,
   the overlay decision of `ADR-internal-repository-viewer`; repair every citation of retired IDs.
4. **Viewer contract evidence stays**: the `viewer` evidence source, Vitest rule tags and `§6.1` remain; only tags
   of removed rules go.
5. **Remaining viewer code-sweep findings** (materials/findings.md) are applied to what survives: V1 (fix theme
   persistence so a saved theme is restored), V2, V3, V4, V6 (only for remaining sites), V11, V12/V13 if their code
   survives; V10/X6: declare the viewer's direct `devkit-dist` and `devkit-advisory` dependencies and keep its
   `devkit-agt` dependency. V5, V7, V8, V9 disappear with their features.


## 2. User Stories

- **US-1**: As a developer/agent, I want to implement viewer-reduction so that system capabilities are extended.

## 3. Non-Goals

1. **No replacement**: no server-side index, search or dashboard replaces what is removed.
2. **No change outside the viewer's behavior**: `devkit docs`, roadmap and milestone commands, and the handbook
   generator are unchanged.
3. **History stays**: completed specs, `docs/materials/` and superseded ADR bodies keep their text.
4. **No general cleanup** outside `packages/devkit-viewer/` and the documents that describe it; the code-cleanup
   unit owns the rest.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] <scenario>
- **Given** <precondition>
- **When** <action>
- **Then** <expected result>
