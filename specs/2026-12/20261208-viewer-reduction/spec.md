---
id: SPEC-viewer-reduction
title: Trim the viewer's book, supersession panel and planning overlay
status: planned
created: 2026-12-08
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-viewer-reduction] viewer-reduction

## 1. Problem Statement & Motivation

The Living Spec viewer (`devkit-viewer`) carries more frontend than the owner uses. Two features see little use for
their cost: the Living Spec book on the Read tab (chapter grouping of all of `docs/` with search) and the
decision-supersession panel; and the Planning overlay reads `proposal.md` from other `plan-<slug>` worktrees and
branches through git for a rarely needed view. The owner wants the frontend trimmed while the views they use stay.

Agreed intent (user, after reviewing a per-feature usefulness rating): remove the Living Spec book with its search,
the decision-supersession panel and the Planning overlay; keep everything else.

### Decisions (Do not re-ask; decided by: user)

1. **Kept**: `devkit viewer serve` and the HTTP server; `/api/repos`, `/info`, `/tree`, `/blob`, `/dashboard-list`;
   the Files tab (tree, single-document render, raw view, Mermaid, theme); the Dashboard tab; the Roadmap tab; the
   Proposals and Specs tabs; the Read tab's handbook view; the formal-references panel; the supporting-file reader;
   the document index those features use.
2. **Removed**: the Living Spec book on the Read tab (chapter grouping, ID-link book navigation, retired filter and
   its search; `KnowledgeSidebar` search and whatever only the book uses); the decision-supersession panel
   (`SupersessionSummary`, `supersession.ts`, its trigger in `SddViewer.svelte`); the Planning overlay (backend
   `repositories/planning.py`, `/planning-proposals`, the `source=` parameter and its errors, frontend
   `api/planning.ts`, the overlay in Dashboard/Proposals and the Planning badge). Code shared with kept features
   stays. If the Read tab keeps only the handbook, it shows the handbook alone; when no handbook exists, the tab is
   hidden or says so, whichever is simpler, documented.
3. **Living Spec follows the code, retired without shims**: rewrite `CAP-VIEW-repository-viewer` to the kept
   behavior, retiring the rule IDs of removed features (all of §4.4 decision supersession; the §4.5 rules that only
   describe the book or its search, e.g. `#search`; `#proposed-changes`) per the document model's retirement rules;
   rewrite §2.1/§4.2 overlay text; retire `UC-read-decision-supersession`, `UX-decision-supersession` and the
   supersession part of `UX-view-decision` (retire it if nothing else remains); record the reversal in a new ADR
   superseding `ADR-viewer-indexed-decision-supersession` and, in part, the Planning-overlay decision of
   `ADR-internal-repository-viewer`; repair every citation of retired IDs (e.g. `ADR-living-spec-lifecycle-status`).
4. **Viewer contract evidence stays**: the `viewer` evidence source and Vitest rule tags remain; only tags of retired
   rules go.
5. **Remaining viewer code-sweep findings** (materials/findings.md) are applied to what survives: V1 (fix theme
   persistence so a saved theme is restored), V2, V3, V4, V5 (roadmap: suppress only 404 blob errors), V6, V7,
   V11, V12, V13 if its code survives, V9 (remove the hidden sr-only "AI Assistant Instructions" block from the
   Dashboard and its pinning test); V10/X6: declare the viewer's direct `devkit-dist` and `devkit-advisory`
   dependencies, keep `devkit-agt`. V8 and X7 stay report-only.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement viewer-reduction so that system capabilities are extended.

## 3. Non-Goals

1. **No replacement**: no server-side search or other view replaces what is removed.
2. **Kept features unchanged**: Dashboard, Roadmap, Proposals/Specs, Files, references panel and handbook keep
   their behavior apart from the code-sweep fixes of Decision 5.
3. **No change outside the viewer's behavior**: `devkit docs`, roadmap and milestone commands, and the handbook
   generator are unchanged.
4. **History stays**: completed specs, `docs/materials/` and superseded ADR bodies keep their text.
5. **No general cleanup** outside `packages/devkit-viewer/` and the documents that describe it; the code-cleanup
   unit owns the rest.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] <scenario>
- **Given** <precondition>
- **When** <action>
- **Then** <expected result>
