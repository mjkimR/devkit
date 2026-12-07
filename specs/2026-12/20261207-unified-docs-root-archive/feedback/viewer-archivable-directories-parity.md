---
id: FB-viewer-archivable-directories-parity
title: The viewer's archivable directory list has no parity check against the kind table
scope: repo
kind: suggestion
category: missing-capability
target: packages/devkit-viewer/frontend/src/api/identity.ts
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-07
---

# [FB-viewer-archivable-directories-parity] The viewer's archivable directory list has no parity check against the kind table

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: devkit-docs derives the archivable directories from its kind table (`archivable_directories()` in `models/archive.py`). The viewer frontend keeps a hand-written regex of the same eight directories (`ARCHIVED` in `identity.ts`), with a comment asking the two to stay equal. `layout.test.ts` pins the eight names on the TypeScript side only.
- **Proposed Procedure**: Add a repository-level parity check, for example a `tools/devkit-dev` test that compares the regex alternation in `identity.ts` with `archivable_directories()`, or generate the TypeScript constant from the kind table.
- **Expected Benefit**: If a Living Spec kind is added or renamed in the kind table, a test fails until the viewer's book group, area and artifact classification of archived documents are updated too.
- **Cost & Risk**: One small cross-package test in the dev tooling, which reads one TypeScript file. devkit-viewer's Python package does not depend on devkit-docs, so the check cannot live in the viewer's own tests.
- **Attempted**: Hypothesis. `SPEC-unified-docs-root-archive` pinned the TypeScript side and left the cross-language check out of scope, because `tools/devkit-dev` lay outside its write scope.

## Diagnostic Details

- **Reproduction**: not applicable (no failure today; the two lists agree).
- **Expected / Actual**: Expected: one source of truth, or a check that ties the two lists together. Actual: two independent lists linked only by a comment.
- **Versions**: branch `dev-unified-docs-root-archive`.
- **Conditions**: This applies whenever the docs kind table changes.
- **Workarounds Attempted**: Added the keep-equal comment and the eight-directory TypeScript test.
- **Related Assets**: `packages/devkit-docs/src/devkit_docs/features/documents/models/archive.py`, `packages/devkit-viewer/frontend/src/api/identity.ts`, `packages/devkit-viewer/frontend/src/api/layout.test.ts`, `CAP-VIEW-repository-viewer#archived-formal-documents`.

## Evidence

```text
Code review rounds 1 (drift and edge lenses) and 2 of this spec raised the gap at P3. Round 2 accepted the
TypeScript-side pin, plus a waiver of the cross-language test, as the resolution within this unit's scope.
```
- **Disposition**: session dev-feedback-archive-followups (`tools/devkit-dev/tests/integration/test_viewer_archive_parity.py`): a repository-level test compares the viewer's `ARCHIVED` alternation in `identity.ts` with `archivable_directories()`; verified green at head and red with an extra directory added to the regex.
