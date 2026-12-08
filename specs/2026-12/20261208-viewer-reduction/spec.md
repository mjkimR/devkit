---
id: SPEC-viewer-reduction
title: Trim the viewer's book, supersession panel and planning overlay
status: in-progress
created: 2026-12-08
summary: "Remove the viewer's Living Spec book with its search, the decision-supersession panel and the Planning overlay, retire their Living Spec contracts and apply the surviving viewer code-sweep findings."
related_capabilities: [CAP-VIEW-repository-viewer]
related_usecases: [UC-read-formal-document, UC-read-decision-supersession]
workflow: sdd-spec-feature
---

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

- **US-1**: As the repository owner, I want the viewer to carry only the views I use (Dashboard, Roadmap, Proposals,
  Specs, Files, the handbook, the formal-references panel and the supporting reader), so that its frontend is smaller
  and cheaper to keep working.
- **US-2**: As an agent reading the viewer's contracts, I want `CAP-VIEW-repository-viewer` and its use cases, UX
  documents and decisions to describe only the behavior that exists, so that no removed feature reads as current.
- **US-3**: As a maintainer of the viewer, I want the code-sweep defects and duplication in the code that survives
  fixed, so that a saved theme is restored, real roadmap read errors show, and the package declares what it imports.

`UC-read-formal-document` changes: the reader finds formal documents through Files (and a bundle's documents through
Proposals or Specs) instead of the book. `UC-read-decision-supersession` is retired with its surfaces.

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

### [AC-01] The Planning endpoint and source reads are gone
- **Given** a registered repository with a `plan-<slug>` worktree holding `docs/proposals/PROP-<slug>/proposal.md`
- **When** a client requests `GET /api/repos/<id>/planning-proposals`, and `GET /api/repos/<id>/blob?path=README.md&source=worktree:plan-<slug>`
- **Then** the first answers `404` with code `VIEWER_NOT_FOUND`; the second answers `200` with the checkout's
  `README.md` (the `source` parameter is ignored like `ref`), and the package source contains no
  `VIEWER_SOURCE_UNKNOWN`, `VIEWER_SOURCE_PATH_REFUSED` or `planning` repository module (`rg` count 0 under
  `packages/devkit-viewer/src/devkit_viewer/features`).

### [AC-02] The frontend shows the checkout's proposals only
- **Given** the frontend data source
- **When** the Dashboard proposal section or the Proposals tab loads
- **Then** `RepositoryDataSource` has no `planningProposals`, `planningTree` or `planningBlob` member, no request
  names `planning-proposals` or `source=`, cards and list entries show no Planning source badge, and the Dashboard
  shows no overlay note; the checkout's proposal cards, counts and Proposals bundle reads keep their tested behavior.

### [AC-03] The Read tab shows the handbook alone
- **Given** a repository with `handbook/manifest.json`, and one without it
- **When** the Read tab opens
- **Then** with a manifest it shows the handbook page after reading at most the manifest, `VERSION` and one page and
  nothing under `docs/` or `specs/`; without one it reads only the manifest and says the repository has no
  `handbook/manifest.json`; in both cases no `Living Spec book` or `Handbook` control exists and no document index
  starts.

### [AC-04] The Living Spec book and its search are gone
- **Given** the built frontend source
- **When** the viewer is used on any tab
- **Then** no chapter-grouped view of `docs/`, `Search ID, alias or text` field, `Include retired` filter or book
  request state exists (no `bookGroup`, `bookGroups`, `byBookArea`, `bookRequested` symbol remains under
  `frontend/src`), and the Proposals and Specs lists keep their `Search title or ID`, status, priority, size, area
  and Include completed filters.

### [AC-05] The decision-supersession panel is gone
- **Given** an ADR that supersedes another, opened rendered in Files or in a Proposals/Specs bundle
- **When** it renders
- **Then** no Supersedes, Superseded by or Proposed supersession group is shown; `SupersessionSummary.svelte`,
  `supersession.ts` and their tests are deleted; Files requests the document index only for a rendered document with
  formal context, and the formal-references panel keeps its tested behavior.

### [AC-06] Kept views keep their behavior
- **Given** the kept features of Decision 1
- **When** `just viewer lint`, `just viewer check` and `just viewer test` run
- **Then** each exits `0`; tests of the Dashboard, Roadmap, Proposals/Specs, Files, the references panel, the
  supporting reader, the handbook and the document index stay, with no assertion weakened, skipped or focused;
  tests whose only subject was a removed feature are deleted with it, and tests of kept rules that ran through the
  book run through a kept surface (Files or a Proposals/Specs bundle) or the underlying module.

### [AC-07] The surviving code-sweep findings are applied
- **Given** findings V1–V7, V9, V11–V13 and V10/X6 of `materials/findings.md`
- **When** the change lands
- **Then** a stored `sdd-theme` of `light` renders the viewer light after a reload (a test mounts the app without a
  `theme` prop); the roadmap loader suppresses only blob errors whose message starts with `HTTP 404` and lists every
  other failure in its errors (a test); the Dashboard renders no `AI Assistant Instructions` text and its pinning test
  is gone; base64/UTF-8 blob decoding exists once; the eager `currentBlob.html` render is gone; proposal and feedback
  path predicates and the bounded blob-read pool each exist once; `api/repository.ts` exposes no `any`-typed member,
  no unused `TreeItem.sha` and no array-shaped tree branch; `isMilestonePath` is imported from its owner without a
  pass-through re-export; and `BundleHeader` has no unused `view` prop (if it survives). V8 and X7 stay report-only.

### [AC-08] The package declares its direct dependencies
- **Given** `packages/devkit-viewer/pyproject.toml`
- **When** `uv lock --check` runs
- **Then** it exits `0`, and the project declares `devkit-dist` and `devkit-advisory` at their workspace versions
  with workspace sources, keeping `devkit-agt` and `devkit-core`.

### [AC-09] The Living Spec describes only the kept viewer
- **Given** the retired IDs of Assumption 5 and the retired documents of Assumption 7
- **When** `uv run devkit rules check --ci --base 640cebe0e` runs
- **Then** it exits `0`; no current document, test tag or `CONTRACT_RULES` entry cites a retired rule ID;
  `UC-read-decision-supersession`, `UX-decision-supersession` and `UX-view-decision` have `status: retired` under
  `docs/_archive/`; `ADR-viewer-indexed-decision-supersession` is `superseded` with `superseded_by` naming the new ADR;
  `ADR-internal-repository-viewer` and `ADR-release-handbook` carry the partial-supersession line; and
  `CAP-VIEW-repository-viewer`, `docs/development/reference/viewer.md`, `README.md` and
  `packages/devkit-viewer/README.md` describe no Planning overlay, Living Spec book or supersession panel.

### [AC-10] The committed build matches the source
- **Given** the changed frontend
- **When** `uv run devkit generated check` runs
- **Then** it exits `0` with `viewer-assets` current.

## 5. Assumptions

1. **Read tab without a handbook**: the tab stays in the rail and says the repository has no
   `handbook/manifest.json` (the existing absence message, without the book control); hiding the tab would need a
   manifest read before the rail renders. Reason: simpler, and a manifest failure keeps its existing error message.
2. **Read tab identity**: the Read tab renders the handbook view directly from `SddViewer`; `KnowledgeViews` serves
   Proposals and Specs only. The internal view id `book` becomes `read`; the label stays `Read` and its title becomes
   `Release handbook`.
3. **Search kept for bundles**: "its search" in Decision 2 is the book's `Search ID, alias or text` field and its
   Include retired filter. The Proposals and Specs list keeps its `Search title or ID` field (Non-Goal 2).
4. **Index triggers in Files**: without the supersession trigger, Files requests the document index only for a
   rendered document with formal context (`hasFormalContext`); an ADR without typed formal relations no longer
   starts a scan in Files, so its prose `[ID]` references stay plain text there.
5. **Rule IDs**: column-0 numbered rules of `CAP-VIEW-repository-viewer` are retired by deleting them and every
   citation and tag (`capability-writing`, Rule IDs). The retired IDs are exactly: §4.4 `#surfaces`, `#derivation`,
   `#supersession-identity`, `#replacement-scope`, `#statement-text`, `#proposed-changes`,
   `#loading-and-uncertainty`, `#freshness`, `#read-budget`, `#navigation-and-safety`; §4.5 `#search`, `#retirement`,
   `#direct-targets`. Every other rule keeps its ID; one that mentions the book, the Read tab's book, Planning
   content or search is rewritten to the kept behavior (e.g. `#independent-detail`, `#living-spec-status-labels`,
   `#delivered-layout`, `#source-controls`, `#supporting-reads`, `#support-identity-isolation`,
   `#archived-formal-documents`, `#index-budget`). Bullet items of §2.1, §4.2 and §4.3 carry no rule ID and are
   rewritten or deleted with their sections.
6. **Decisions recorded**: one new ADR supersedes `ADR-viewer-indexed-decision-supersession` wholly and, in part,
   the Planning-overlay clauses of `ADR-internal-repository-viewer` and the book-on-request clauses of
   `ADR-release-handbook`, and the Include retired hiding clause of `ADR-living-spec-lifecycle-status`; the
   handbook-first clauses of `ADR-release-handbook` and the status-label clause of
   `ADR-living-spec-lifecycle-status` stay in force.
7. **Retired documents**: `UC-read-decision-supersession`, `UX-decision-supersession` and `UX-view-decision` (wholly
   about supersession) are retired and moved under `docs/_archive/`. `UX-browse-formal-documents` is rewritten to the
   Files reading flow rather than retired, because formal documents are still read there with references.
8. **V6 scope**: the shared `isProposalPath`/`isFeedbackPath` helpers apply to the frontend; the backend
   `worktree.py` predicate stays (one Python owner; X7 is report-only).
9. **Baseline**: the outcome baseline is main `640cebe0e` measured on this branch's base commit read-only (file and
   line counts of `packages/devkit-viewer/frontend/src` and the committed build size), recorded in the final report.
