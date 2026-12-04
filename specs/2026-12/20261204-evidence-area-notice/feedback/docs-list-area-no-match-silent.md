---
id: FB-docs-list-area-no-match-silent
title: devkit docs list --area prints an empty page without a notice when the text matches no area
scope: repo
kind: suggestion
category: missing-capability
target: devkit docs list
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-04
---

# [FB-docs-list-area-no-match-silent] devkit docs list --area prints an empty page without a notice when the text matches no area

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: `devkit docs list --area <text>` keeps the documents whose frontmatter `area` contains the
  text, the same case-insensitive substring match `devkit docs evidence --area` uses. A text that matches no area,
  such as a capability ID prefix, prints `[PAGE: total=0 ...]` and no notice. `SPEC-evidence-area-notice` added the
  notice `EVIDENCE_AREA_NO_MATCH` to `devkit docs evidence` only and left `list` out of scope.
- **Proposed Procedure**: return a `NOTICE` (for example `DOCS_LIST_AREA_UNKNOWN`, beside `DOCS_LIST_STATUS_UNKNOWN`)
  when no indexed document of the wanted kinds has an area containing the text, naming the existing areas in its
  fix; keep the match unchanged.
- **Expected Benefit**: an agent that passes an ID prefix or a typo to `list --area` learns the valid areas in one
  call, as it now does with `evidence --area`.
- **Cost & Risk**: the list filter combines with kind, status, file and `--where`; the notice must judge the area
  alone so a combination that is merely empty does not trigger it. A `CAP-DOCS-document-lookup` contract change.
- **Attempted**: hypothesis; only the current behavior was observed.

## Diagnostic Details

- **Reproduction**: `uv run devkit docs list --area WT` in the repository.
- **Expected / Actual**: a no-match notice / `[PAGE: total=0 offset=0 limit=20 count=0 next=- hidden=0]`, exit `0`.
- **Versions**: repository head of `SPEC-evidence-area-notice` Development.
- **Conditions**: any `--area` text not contained in a document's frontmatter `area`.
- **Workarounds Attempted**: not attempted.
- **Related Assets**: `devkit docs list`, `CAP-DOCS-document-lookup`, `EVIDENCE_AREA_NO_MATCH`.

## Evidence

```text
uv run devkit docs list --area WT -> [PAGE: total=0 offset=0 limit=20 count=0 next=- hidden=0], no stderr notice
```

## Resolution

- **Disposition**: SPEC-docs-list-area-notice: `devkit docs list --area` with no match among the documents the other filters select emits notice DOCS_LIST_AREA_NO_MATCH naming their areas, exit unchanged; five contract tests verify it. The notice is judged against the other filters' selection, so an empty combination of other filters lists no areas.
