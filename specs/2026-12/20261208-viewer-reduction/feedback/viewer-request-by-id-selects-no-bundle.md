---
id: FB-viewer-request-by-id-selects-no-bundle
title: A Proposals or Specs request by document ID resolves but selects no bundle
scope: repo
kind: suggestion
category: other
target: packages/devkit-viewer/frontend/src/features/knowledge/KnowledgeViews.svelte
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-08
---

# [FB-viewer-request-by-id-selects-no-bundle] A Proposals or Specs request by document ID resolves but selects no bundle

## 2. Suggestion / Change Request (suggestion, change-request)

Nature: a latent viewer defect in kept code outside this unit's agreed scope.

- **Current Procedure**: The request effect resolves an ID-form `requestedPath` to a document, then finds the bundle
  with `path.startsWith(<bundle directory>)` on the request text, so an ID request clears the error but selects
  nothing.
- **Proposed Procedure**: Match the bundle by the resolved document's path, or accept only path requests and drop the
  ID branch.
- **Expected Benefit**: An ID request opens its bundle, or the dead branch goes.
- **Cost & Risk**: Low; today every request comes from the Dashboard as a path, so no user path reaches it.
- **Attempted**: Observed while adding a test for ID-form requests; a test asserting the resolved bundle failed, and
  only the unavailable-reason tests were kept.

## Diagnostic Details

- **Reproduction**: Render `KnowledgeViews` with `view: 'proposals'` and `requestedPath: 'PROP-b'`.
- **Expected / Actual**: Expected bundle `Checkout B` selected; actual no bundle header.
- **Versions**: dev-viewer-reduction head.
- **Conditions**: ID-form request only.
- **Workarounds Attempted**: not applicable.
- **Related Assets**: `CAP-VIEW-repository-viewer` section 4.1 Card selection.

## Evidence

```text
KnowledgeViews.svelte: const entry = candidates.find((d) => path.startsWith(d.path.slice(0, d.path.lastIndexOf('/') + 1)));
vitest: "expected undefined to be 'Checkout B'" for requestedPath 'PROP-b'.
```

## Disposition

- **Disposition**: dev-repo-hygiene-fixes
  (`packages/devkit-viewer/frontend/src/features/knowledge/KnowledgeViews.svelte`, `KnowledgeViews.test.ts`, the
  rebuilt `packages/devkit-viewer/src/devkit_viewer/static/` page): the request effect matches the bundle and the
  detail on the resolved document's path, keeping the unavailable-reason handling, so an ID request opens its bundle;
  verified by the vitest case `opens the bundle of a checkout proposal requested by its ID` (red before the fix).
