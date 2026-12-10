---
id: FB-readme-guides-description-omits-human-guides
title: Root README calls guides/ agent-facing installation guides only
scope: repo
kind: change-request
category: docs-mismatch
target: README.md
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-10
---

# [FB-readme-guides-description-omits-human-guides] Root README calls guides/ agent-facing installation guides only

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: The root README repository map describes `guides/` as the agent-facing installation guides.
- **Proposed Procedure**: Also name the human bundle usage guides under `guides/bundles/` (now
  `guides/bundles/app-uiux-improve.md`, which no agent-read file links).
- **Expected Benefit**: The map matches the tree; readers do not treat the human guide as agent install guidance.
- **Cost & Risk**: One README line.
- **Attempted**: Not changed in `SPEC-bundle-guidance-dedup`: the root README was outside its write scope.

## Diagnostic Details

- **Reproduction**: Read the root README repository map and list `guides/`.
- **Expected / Actual**: Expected the map to cover `guides/bundles/`; it does not.
- **Versions**: Branch head of `SPEC-bundle-guidance-dedup`.
- **Conditions**: After the app-uiux-improve guide moved out of its bundle.
- **Workarounds Attempted**: not attempted.
- **Related Assets**: `README.md`, `guides/bundles/app-uiux-improve.md`, `CAP-DLV-uiux-improvement`.

## Evidence

```text
README.md: "guides/ ... the agent-facing installation guides"; guides/bundles/app-uiux-improve.md is a human usage guide.
```

## Disposition

- **Disposition (resolved)**: `SPEC-dedup-feedback-fixes` names the human bundle usage guides under
  `guides/bundles/` beside the agent-facing installation guides in the root README repository map (AC-06).
