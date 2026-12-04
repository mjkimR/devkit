---
id: FB-evidence-area-filter-no-match-silent
title: devkit docs evidence --area reports zero rules without a notice when the text matches no capability area
scope: repo
kind: friction
category: missing-capability
target: devkit docs evidence
origin: agent
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-03
---

# [FB-evidence-area-filter-no-match-silent] devkit docs evidence --area reports zero rules without a notice when the text matches no capability area

## 1. Friction / Question (friction, question)

- **Context**: Planning measured the rules of the capability areas a backfill proposal names by their ID prefixes
  (DIST, HARN, WT, CMP and so on) with `devkit docs evidence --area <prefix>`.
- **Expectation**: An `--area` text that matches no capability says so, as the area names in briefs are often ID
  prefixes.
- **Actual**: `--area` keeps capabilities whose frontmatter `area` contains the text. `DIST` or `HARN` happen to match
  `distribution` and `harness`, but `WT` and `CMP` match nothing and print `rules=0 covered=0 uncovered=0` with no
  notice, which reads like an area without rules.
- **Workaround (or Interpretation Chosen)**: Counted rules from the full JSON report by ID prefix and reran `--area`
  with the frontmatter values (`worktree`, `compact`).
- **Suggestion**: Emit a notice with a stable code when `--area` keeps no capability, naming the existing area values,
  or also match the capability ID area prefix.

## Diagnostic Details

- **Reproduction**: `uv run devkit docs evidence --area WT` in the repository at 6c65d74b5.
- **Expected / Actual**: a no-match notice / `[EVIDENCE_SUMMARY: rules=0 covered=0 uncovered=0 ...]` and an empty page.
- **Versions**: repository head 6c65d74b5.
- **Conditions**: any `--area` text not contained in a capability's frontmatter `area`.
- **Workarounds Attempted**: frontmatter area values; full JSON report grouped by ID prefix; both succeeded.
- **Related Assets**: `CAP-DOCS-contract-evidence`, `devkit docs evidence --help`.

## Evidence

```text
--area WT      -> rules=0 covered=0 uncovered=0
--area worktree -> rules=4 covered=0 uncovered=4
--area CMP     -> rules=0 ...; --area compact -> rules=6 ...
```

## Resolution

- **Disposition**: SPEC-evidence-area-notice: `devkit docs evidence --area` with no match emits notice EVIDENCE_AREA_NO_MATCH naming the existing areas; four contract tests verify it.
