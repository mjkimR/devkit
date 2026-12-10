---
id: FB-handoff-rewrites-remark-files
title: Proposal handoff rewrites handed-off proposal IDs inside volatile remark files
scope: repo
kind: change-request
category: docs-mismatch
target: packages/devkit-spec/src/devkit_spec/features/proposals/services/rewrite.py
origin: agent
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-09
---

# [FB-handoff-rewrites-remark-files] Proposal handoff rewrites handed-off proposal IDs inside volatile remark files

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: `devkit spec handoff` walks every Markdown file under `docs/` (`markdown_files`), the remark
  stores `docs/remarks/` and `docs/packages/<name>/remarks/` included, and rewrites a handed-off `PROP-<slug>` it finds
  there. `CAP-DOCS-volatile-remarks#authored-resolution` therefore carries `[partial]` with that limit.
- **Proposed Procedure**: `markdown_files` skips every path for which
  `devkit_docs.features.documents.in_remark_store` holds (devkit-spec already depends on devkit-docs); add a handoff
  test keeping a remark file byte-identical; then drop the `[partial]` marker and its limit sentence.
- **Expected Benefit**: only `devkit docs remarks` and authored edits change remark files, as `ADR-volatile-remark-store`
  decides; `renew` already writes the `SPEC-<slug>` form in `targets` and `tracked_by`, and readers resolve a handed-off
  ID in the body.
- **Cost & Risk**: a remark body keeps naming the handed-off proposal, which every reader already resolves.
- **Attempted**: hypothesis; the fix lies in `packages/devkit-spec/`, outside the write scope of
  `SPEC-volatile-remarks-store`.

## Diagnostic Details

- **Reproduction**: review-01 drift lens probe: `markdown_files` of the handoff rewrite lists
  `docs/remarks/alpha/<remark-id>.md`.
- **Expected / Actual**: expected no remark file among the handoff's rewrite candidates; actual: listed.
- **Versions**: branch `dev-volatile-remarks-store`.
- **Conditions**: a remark naming a proposal that is then handed off.
- **Workarounds Attempted**: the capability states the limit.
- **Related Assets**: `CAP-DOCS-volatile-remarks`, `CAP-DOCS-document-model#index-exclusions`.

## Evidence

```text
packages/devkit-spec/src/devkit_spec/features/proposals/services/rewrite.py:132-155 markdown_files walks docs/ with no
remark-store skip; rewrite_ids rewrites non-document files through their body references.
```

## Disposition

Resolved by `SPEC-handoff-skips-remark-files`. `markdown_files` of the handoff rewrite no longer walks a directory for
which `in_remark_store` holds, so neither the link nor the ID rewrite reaches a remark file under `docs/remarks/` or
`docs/packages/<name>/remarks/`. Verified by `test_leaves_remark_files_byte_identical` (Red before the fix, Green
after), the unchanged handoff rewriting tests and an independent code review. The `[partial]` marker of
`CAP-DOCS-volatile-remarks#authored-resolution` stays: its Limit now names only the `RULE-markdown-link` fix, a
separate gap in devkit-agt that the spec records as a non-goal.
