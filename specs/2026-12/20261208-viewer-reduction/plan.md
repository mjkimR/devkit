---
id: PLAN-viewer-reduction
spec: SPEC-viewer-reduction
---

# Technical Plan: `SPEC-viewer-reduction` viewer-reduction

## 1. Constitution & Invariant Review

- Reversing accepted decisions needs a new ADR: `ADR-viewer-indexed-decision-supersession` (whole),
  `ADR-internal-repository-viewer` (the Planning-overlay clauses) and `ADR-release-handbook` (the book-on-request
  clauses) are superseded by one new ADR, ADR-viewer-reduction (planned,
  `docs/decisions/2026-12/20261208-viewer-reduction.md`), per `decision-writing` Supersession.
- `CAP-VIEW-repository-viewer` changes contract: its removed rules are deleted (no `[planned]` replacement: Non-Goal
  1), and rewritten rules keep their IDs (`capability-writing`, Rule IDs). Retired documents follow
  `living-spec-writing` (status `retired`, `git mv` under `docs/_archive/<kind>/viewer/`).
- Architecture: no new feature edge or layer. `devkit_viewer.features.browse` loses `repositories/planning.py`; the
  remaining layers (`cli`, `http`, `usecases`, `repositories`, `models`) keep their shape. Declaring `devkit-dist` and
  `devkit-advisory` makes existing imports explicit and adds no edge (`ARCH-05-2-components`).
- `CAP-DOCS-contract-evidence` §3.7 (`viewer` evidence source) is unchanged; only tags of retired rules go
  (Decision 4).

## 2. Architecture Overview & Impact

| Area | Change | AC |
| --- | --- | --- |
| Backend `features/browse` | Delete `repositories/planning.py`; `ReadRepositoryUseCase` drops `planning-proposals` and `source`; `models/errors.py` drops `source_unknown`/`source_path_refused`; `http/server.py` stops passing `source` and its docstring drops the endpoint; `tests/integration/features/browse/test_planning.py` deleted, server tests assert the 404 and the ignored `source`. | AC-01 |
| `pyproject.toml`, `uv.lock` | Add `devkit-dist==0.1.6` and `devkit-advisory==0.1.6` with workspace sources; keep `devkit-agt`, `devkit-core`; `uv lock` by the orchestrator. | AC-08 |
| Frontend data layer | `api/repository.ts` drops the three Planning members, `PlanningSource`, `PlanningProposals`; `api/planning.ts` and its test deleted; `testing/source.ts` follows. | AC-02 |
| Frontend Read tab | `SddViewer` renders `HandbookView` for view `read`; book request state, `bookGroup`/`bookGroups`/`byBookArea`, the book branch of `KnowledgeViews`/`KnowledgeSidebar`/`ChapterSection` and `HandbookView`'s book control go; `NavigationRail` retitles the tab. | AC-03, AC-04 |
| Frontend supersession | Delete `SupersessionSummary.svelte`, `supersession.ts` and their tests; `DocumentViewer`, `ChapterSection` and `SddViewer` drop the panel and the `isDecision` index trigger. | AC-05 |
| Frontend Dashboard/Proposals | Drop overlay loading, badges and notes in `features/dashboard/*` and `KnowledgeViews`. | AC-02 |
| Frontend sweep (wave 2) | V1 theme, V2, V3, V4 one decoder, V5 roadmap 404-only, V6 `isProposalPath`/`isFeedbackPath`, V7 one `readBlobs` pool, V9 sr-only block, V11 typed `repository.ts`, V12 no re-export, V13 `BundleHeader` prop. | AC-07 |
| `vite.config.ts` | `CONTRACT_RULES` loses the 13 retired IDs of spec Assumption 5. | AC-09 |
| Living Spec | CAP-VIEW rewrite; retire UC/UX documents; new ADR and supersession lines; reference repair; reference and READMEs. | AC-09 |
| Committed build | `uv run devkit generated regen viewer-assets` by the orchestrator after wave 2. | AC-10 |

### Choices (recommended option, reason)

- **Read tab without handbook**: keep the tab with the absence message (spec Assumption 1): no extra pre-render read.
- **View id**: rename `book` to `read` so no identifier names the removed feature; it is internal state, not a URL.
- **Formal reading tests**: tests of kept rules that drove the book (`FormalReading.test.ts`,
  `NavigationRegression.test.ts`, `HandbookMode.test.ts`) move onto Files (`SddViewer`), a Proposals/Specs bundle, or
  the underlying module (`formal`, `documents`, `identity`); a test whose only subject is the book, its search, the
  retired filter or direct-target pinning is deleted.
- **Supersession parse helpers**: a helper in `documents.ts` or `identity.ts` used only by `supersession.ts` goes
  with it; helpers the references panel uses stay.

## 3. Component & Interface Design

The HTTP API after the change (`docs/development/reference/viewer.md` owns the syntax):

```text
GET /api/repos                                     {"repos": [{"id", "default_branch"}]}
GET /api/repos/<id>/info                           {"repo_id", "default_branch"}
GET /api/repos/<id>/tree?path=[&recursive=true]    {"items": [...]}
GET /api/repos/<id>/blob?path=                     {"path", "encoding": "base64", "content", "size"}
GET /api/repos/<id>/dashboard-list?path=<section>  {"items": [...], "errors": [...]}
```

Any other `/api/...` path, `planning-proposals` included, is `404 VIEWER_NOT_FOUND`; `ref` and `source` query
parameters are ignored.

```ts
export interface RepositoryDataSource {
	info(signal: AbortSignal): Promise<RepositoryInfo>;
	tree(path: string, signal: AbortSignal): Promise<TreeResponse>;
	treeRecursive(path: string, signal: AbortSignal): Promise<TreeResponse>;
	blob(path: string, signal: AbortSignal): Promise<BlobResponse>;
	dashboardList(section: string, signal: AbortSignal): Promise<DashboardListResponse>;
}
```

Codes removed: `VIEWER_SOURCE_UNKNOWN`, `VIEWER_SOURCE_PATH_REFUSED` (owner: `CAP-VIEW-repository-viewer` §2 and the
reference code table). No persisted format, identity derivation or ordering is introduced. Browser storage keys
`sdd-theme` and `sdd-handbook-lang` are unchanged; V1 makes `sdd-theme` effective again.

## 4. Error Handling & Edge Cases

- A stale client calling `planning-proposals` gets `404 VIEWER_NOT_FOUND`, like any unknown endpoint.
- Roadmap (V5): a blob rejection matching `/^HTTP 404(?:\b|:)/` is skipped silently (a listed file removed between
  list and read); any other rejection is listed in the loader's `errors` with its path.
- Theme (V1): an explicit `theme` prop still wins; without it the stored value, else `dark`.

## 5. Design, domain and operations impact

- Design: no `DESIGN-*` document covers the viewer's frontend; unaffected.
- Domain: the glossary and domain documents name no viewer surface removed here; unaffected.
- Operations: `docs/development/reference/viewer.md` (reference) is updated; no operations document covers the
  viewer.

## 6. Verification & Test Plan

Per task, on the combined tree in this worktree:

- AC-01: `uv run pytest packages/devkit-viewer/tests -q` (server 404 and ignored `source`).
- AC-02–AC-07: `just viewer install && just viewer lint && just viewer check && just viewer test && just viewer build`
  (the `[FRONTEND_CHECK: ...]` line), plus the `rg` absence checks the ACs name.
- AC-08: `uv lock --check`.
- AC-09: `uv run devkit rules check --ci --base 640cebe0e`; `rg` for retired rule IDs outside history.
- AC-10: `uv run devkit generated check`.
- Whole: `just lint-check`, `just check`, `just test-affected --base 640cebe0e` (with its `mode=full` fallback).
- Outcome: frontend source file and line counts and committed build size at the base `640cebe0e` (read through
  `git ls-tree`/`git show`, no checkout) and at the head.
