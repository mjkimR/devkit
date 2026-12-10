---
id: FB-retirement-pointer-decision-reading
title: Pointing dropped planned documents at the retirement procedure kept deletion
scope: repo
kind: question
category: spec-ambiguity
target: CAP-DLV-adaptive-development
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-10
---

# [FB-retirement-pointer-decision-reading] Pointing dropped planned documents at the retirement procedure kept deletion

## 1. Friction / Question (friction, question)

- **Context**: Host decision 5 of `SPEC-adaptive-docs-alignment`: replace "delete or retire" for a dropped planned
  document with a pointer to the docs retirement procedure.
- **Expectation**: The decision either keeps or removes deletion explicitly.
- **Actual**: Removing deletion contradicts `ADR-adaptive-doc-first-direction` clause 4 ("deleted or retired"),
  which the reconcile review reported as P1.
- **Workaround (or Interpretation Chosen)**: Kept "delete or retire" and named the `living-spec-writing` retirement
  procedure for a retirement, so the ADR trace holds.
- **Suggestion**: Confirm. If retirement only is wanted, write an ADR that supersedes clause 4 in part, then narrow
  `CAP-DLV-adaptive-development#planned-direction-upkeep` and the adaptive documents reference.

## Diagnostic Details

- **Reproduction**: not applicable.
- **Expected / Actual**: not applicable.
- **Versions**: worktree head of `SPEC-adaptive-docs-alignment`.
- **Conditions**: not applicable.
- **Workarounds Attempted**: The narrowing was tried and reverted after the reconcile review.
- **Related Assets**: `UC-advance-an-idea` extension 6c.

## Evidence

```text
ADR-adaptive-doc-first-direction clause 4: dropped direction is removed, or its document deleted or retired.
reconcile-check-01 P1: rule 45 narrowed to retire only without a declared supersession.
```

## Disposition

- **Disposition**: dev-adaptive-docs-followups (`SPEC-adaptive-docs-followups`): confirmed as is. By the user's
  decision, a dropped planned document may be deleted or retired, as `ADR-adaptive-doc-first-direction` clause 4
  decides; no ADR changes, and `CAP-DLV-adaptive-development#planned-direction-upkeep` and the adaptive-dev documents
  reference item 8 keep "delete or retire" with the `living-spec-writing` procedure named for a retirement; verified
  by reading both against the clause.
