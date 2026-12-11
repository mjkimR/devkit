---
id: FB-roadmap-names-retired-sweep-playbook
title: A planned milestone still names the retired sweep playbook
scope: repo
kind: change-request
category: docs-mismatch
target: docs/roadmap/MS-living-spec-status-simplification.md
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-11
---

# [FB-roadmap-names-retired-sweep-playbook] A planned milestone still names the retired sweep playbook

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: `MS-living-spec-status-simplification` names the `sweep` playbook and its docs drift area
  as the drift-absorbing mechanism; `SPEC-essential-package` retired the catalog `maintenance` bundle and its
  playbook, and its write scope did not include roadmap documents.
- **Proposed Procedure**: Replace the three mentions with the `code-sweep` skill's docs drift area of
  `essential:skills` (a Doc-first edit; the milestone is `status: planned`).
- **Expected Benefit**: A planner reading the milestone finds the existing mechanism.
- **Cost & Risk**: Wording only; no decision changes.
- **Attempted**: Hypothesis; found by the `SPEC-essential-package` code review round 1 drift lens.

## Evidence

```text
docs/roadmap/MS-living-spec-status-simplification.md:24, :55, :68 name "the `sweep` playbook".
```

## Disposition

- **Disposition (resolved)**: `SPEC-feedback-followups` (AC-02) replaces the three `sweep` playbook mentions in `MS-living-spec-status-simplification` with the `essential` bundle's `code-sweep` skill (its docs drift area where the original named the drift area); wording only. Verified by the AC-02 `rg` check (0 matches), `devkit rules check` and code review round 1.
