# Viewer code-sweep findings (verified)

Source: code-sweep audit at main 89d5fe4d2. IDs are referenced by spec.md decision 5.

## devkit-viewer
V1 [P1 ask] VIEW/frontend/src/SddViewer.svelte:39,52-54 + state/theme.svelte.ts:4-13 — theme prop defaults 'dark', App never passes it, so saved `sdd-theme` never restored (reload always dark). Fix: optional prop w/o default, or drop persistence.
V2 [P2 ask] VIEW/frontend/src/api/documents.ts:295-306 (+:228) — second image loop dead after sanitize hook; redundant srcset removal.
V3 [P2 ask] SddViewer.svelte:241-258,293-300 + DocumentViewer.svelte:128-129 — currentBlob.html eager render never displayed (wasted render+DOMPurify per open); unused `content` local.
V4 [P2 ask] api/documents.ts:46-56, api/artifacts.ts:17-24, SddViewer.svelte:242-250 — 3 copies of base64/utf-8 blob decoding.
V5 [P2 ask] api/roadmap.ts:113-120,136-137 — `!/proposal.md$/` always false: all blob errors silently dropped (network/5xx too).
V6 [P2 ask] proposal-anchor regex x5 (planning.ts:15, roadmap.ts:32, dashboard/loading.ts:34, KnowledgeViews.svelte:262, dashboard.ts:136), feedback predicate x2 FE + worktree.py:172 — add isProposalPath/isFeedbackPath.
V7 [P2 ask] milestones.ts:76-91 vs dashboard/loading.ts:63-82 (+roadmap/documents/artifacts) — 6-way blob read pool duplicated; readBlobs helper.
V8 [P2 report] milestones.ts:19-68 + roadmap.ts:111-125 vs browse/repositories/worktree.py:147-230 — client re-implements server milestone/proposal discovery.
V9 [P2 ask] features/dashboard/DashboardView.svelte:157-206 (+280-283) — hidden sr-only "AI Assistant Instructions" block read to screen readers; no spec covers it; pinned by DashboardView.test.ts:59-65.
V10 [P2 ask] VIEW/pyproject.toml:14-18 — depends on devkit-agt, imports only devkit_dist + devkit.advisory (transitive).
V11 [P2 ask] api/repository.ts:6-85 — `any`-typed data source, unused TreeItem.sha, array branch for shape server never sends.
V12 [P2 ask] api/roadmap.ts:3 + dashboard.ts:1 — pass-through re-export of isMilestonePath.
V13 [P2 ask] knowledge/BundleHeader.svelte:12,25 — unused `view` prop.

X6 [P2 ask] viewer pyproject: undeclared direct imports (devkit_dist, devkit.advisory).
X7 [P2 report] viewer worktree.py/planning.py re-encode docs/spec layout grammar.
