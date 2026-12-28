---
id: ADR-viewer-reduction
title: Remove the viewer's Living Spec book, supersession panel and Planning overlay
summary: "For a viewer frontend that outgrows its use, we remove the Living Spec book with its search, the decision-supersession panel and the Planning overlay, to keep only the used views at less cost, accepting no in-viewer chapter list, supersession summary or Planning copy."
status: accepted
created_at: 2026-12-08
supersedes: [ADR-viewer-indexed-decision-supersession, ADR-internal-repository-viewer, ADR-release-handbook, ADR-living-spec-lifecycle-status]
---

# [ADR-viewer-reduction] Remove the viewer's Living Spec book, supersession panel and Planning overlay

Superseded in part by `ADR-viewer-area-status-data-path`: the page's one data source has the members `info`, `tree`, `treeRecursive`, `blob` and `dashboardList` only.

## 1. Context & Problem Statement

The viewer (`CAP-VIEW-repository-viewer`) is this repository's internal page for the Living Spec, proposals, specs
and milestones, with one host, `devkit viewer serve` (`ADR-internal-repository-viewer`). Its frontend carries three
features whose use does not pay for their code, tests and contract text:

- The Living Spec book on the Read tab (`ADR-release-handbook`): chapter grouping of all of `docs/`, ID-link book
  navigation, a retired-document filter and its own search.
- The decision-supersession panel (`ADR-viewer-indexed-decision-supersession`): a TypeScript duplicate of the
  document query semantics that derives Supersedes and Superseded by groups for each rendered ADR or PADR.
- The Planning overlay (`ADR-internal-repository-viewer`): an endpoint, a `source` parameter with its own error codes
  and three data-source members that read `proposal.md` from other `plan-<slug>` worktrees and branches through Git.

The owner reads the Dashboard, the Roadmap, the Proposals and Specs tabs, Files with its formal references and
supporting files, and the release handbook; those views stay.

## 2. Decision Drivers

- Keep every view the owner uses with its current behavior.
- Cut frontend code, tests and contract text that no regular reading exercises.
- Keep ordinary content requests free of Git processes.
- Add no replacement view or server-side feature for what is removed.

## 3. Considered Options

- **Keep the three features**: no work; their code, tests, Git reads and contract text keep their maintenance cost
  for little use.
- **Remove the three features and keep every other view** (selected): the frontend, the backend and
  `CAP-VIEW-repository-viewer` shrink; a reader who wants chapter browsing, a supersession summary or a Planning copy
  uses Files, `devkit docs` or the Planning worktree instead.
- **Replace the book search with server-side search**: keeps finding documents by text in the page, but adds a new
  endpoint and backend dependency for a view the owner does not use.

## 4. Decision Outcome

We decided to remove the Living Spec book with its search, the decision-supersession panel and the Planning overlay,
and keep every other view.

- The Read tab shows the release handbook alone; it has no Living Spec book, chapter grouping, book search, retired
  filter or book request. → `CAP-VIEW-repository-viewer` §4.3 (MUST)
- The Read tab lists and reads nothing under `docs/` or `specs/`. → `CAP-VIEW-repository-viewer` §4.3 No index (MUST)
- The document index starts only with a Proposals or Specs view or a rendered Files node with formal context.
  → `CAP-VIEW-repository-viewer` §4.5 One index (MUST)
- A rendered ADR or PADR shows no supersession groups; the formal-references panel keeps current and historical
  context. → `CAP-VIEW-repository-viewer#current-context` (MUST)
- The server has no Planning endpoint, and `source`, like `ref`, is ignored, so no content request starts Git.
  → `CAP-VIEW-repository-viewer` §2 (MUST)
- The page's one data source has the members `info`, `tree`, `treeRecursive`, `blob` and `dashboardList` only.
  → `CAP-VIEW-repository-viewer` §6 (MUST)
- A Dashboard proposal card still opens that proposal in the Proposals tab. → `CAP-VIEW-repository-viewer` §4.1
  (MUST)
- Removing the three features meets "cut code no regular reading exercises" while the kept views meet "keep every
  view the owner uses"; dropping the Planning reads also keeps ordinary requests free of Git.

Supersedes in part `ADR-viewer-indexed-decision-supersession`: every decision (browser derivation of supersession from indexed decisions; the shared summary below the decision header in Read and rendered Files; applied ADR relations separate from proposed PADR changes; incomplete reads kept visible and unresolved identities left unlinked).

Supersedes in part `ADR-internal-repository-viewer`: the Planning proposal overlay clauses (Planning sources from another worktree or the local branch on `plan-<slug>`; checkout cards first with the overlay updating them in place; source-named overlaid entries read only from their own proposal directory), the Planning exception to checkout-only reads, the Planning members of the one data source, and `book` as the internal view id of the Read tab.

Supersedes in part `ADR-release-handbook`: the book-on-request clauses (the `book` rail id and the "Handbook and Living Spec book" title; the Living Spec book control on a manifest failure, in the handbook sidebar and without a handbook; the two gates that render the book only on request; the book request state; the staleness note's pointer to the Living Spec book).

Supersedes in part `ADR-living-spec-lifecycle-status`: the viewer's hiding of retired documents until Include retired is selected.

## 5. Consequences

- **Positive**:
  - The frontend loses the book, the supersession panel, the overlay and their tests; the backend loses its only Git
    reads.
  - `CAP-VIEW-repository-viewer` states fewer rules, and the data source has five members.
- **Negative / Risks**:
  - Formal documents are found through Files or `devkit docs search`, not a chapter list or in-page search.
  - A reader judges supersession from an ADR's frontmatter, its "Superseded in part by" lines or
    `devkit docs refs`, not a viewer summary.
  - A proposal edited on its `plan-<slug>` branch shows its checkout copy until it lands.
- **Follow-ups**:
  - Reconsider a removed view only when the owner reports a recurring reading task that Files, `devkit docs` and the
    kept views do not serve.

## 6. Confirmation

- `uv run devkit rules check` (`RULE-decision-supersession`, `RULE-document-reference`) for the supersession
  metadata, the partial pointers and the absence of retired rule citations.
- `just viewer lint`, `just viewer check`, `just viewer test` and `uv run devkit generated check viewer-assets` for
  the kept views and the committed build.
- `uv run pytest packages/devkit-viewer/tests` for the `404 VIEWER_NOT_FOUND` answer to `planning-proposals` and
  the ignored `source` parameter.
