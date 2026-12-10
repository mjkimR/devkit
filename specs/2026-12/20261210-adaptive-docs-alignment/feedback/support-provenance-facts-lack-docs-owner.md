---
id: FB-support-provenance-facts-lack-docs-owner
title: Support regeneration, shared-support and retirement-provenance rules have no docs bundle owner
scope: repo
kind: change-request
category: instruction-conflict
target: packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/living-spec-writing.md
origin: agent
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-10
---

# [FB-support-provenance-facts-lack-docs-owner] Support regeneration, shared-support and retirement-provenance rules have no docs bundle owner

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: Three formal-maintenance rules are stated only by the approach bundles: regenerate only
  support artifacts whose source changed; inspect other users of shared support before moving or removing it and
  keep each retained artifact under one canonical parent; on retirement keep source provenance and removed source
  coordinates only in historical prose with the source commit. The adaptive-dev documents reference and the spec
  bundle's `spec-sync` formal-documents reference each restate them.
- **Proposed Procedure**: Add them to the docs bundle (`living-spec-writing` retirement section and shared steps) and
  replace both approach copies with pointers.
- **Expected Benefit**: One owner; the approach bundles stop restating document rules, as the rest of their formal
  sections already do.
- **Cost & Risk**: Phrase tests in devkit-adaptive and devkit-spec move with the text.
- **Attempted**: Hypothesis; the adaptive alignment kept its copy because changing docs instructions was a non-goal.

## Diagnostic Details

- **Reproduction**: `rg -n "regenerat|support users|historical prose" packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions` finds nothing.
- **Expected / Actual**: Expected a docs owner; actual only the two approach references.
- **Versions**: worktree head of `SPEC-adaptive-docs-alignment`.
- **Conditions**: not applicable.
- **Workarounds Attempted**: Kept the facts in the adaptive reference (code review P2).
- **Related Assets**: `CAP-DLV-adaptive-development`, `CAP-DOCS-document-model`.

## Evidence

```text
spec-sync/references/formal-documents.md:18-22 retirement provenance and shared support users
adaptive-dev references/documents.md Formal section: same three facts
docs bundle instructions: no match
```

## Disposition

- **Disposition**: dev-adaptive-docs-followups (`packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/living-spec-writing.md`,
  `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/skills/adaptive-dev/references/documents.md`,
  `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-sync/references/formal-documents.md`,
  `CAP-DOCS-documentation-ownership#maintenance`): shared steps 4 and 5 of `living-spec-writing` state support
  regeneration, shared support users and retirement provenance; the adaptive-dev and spec references point at them
  and no longer restate them; verified by the docs, adaptive and spec guidance tests of `SPEC-adaptive-docs-followups`.
