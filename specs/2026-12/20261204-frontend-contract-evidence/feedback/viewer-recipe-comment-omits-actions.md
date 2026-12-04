---
id: FB-viewer-recipe-comment-omits-actions
title: The just viewer recipe comment omits the probe and contract-index actions
scope: repo
kind: change-request
category: other
target: justfile
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-04
---

# [FB-viewer-recipe-comment-omits-actions] The just viewer recipe comment omits the probe and contract-index actions

Documentation drift in the command list `just --list` shows.

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: The `viewer` recipe comment in `justfile` lists "install, lint, check, test, or build", while
  `scripts/viewer.sh` also accepts `probe` and, since `SPEC-frontend-contract-evidence`, `contract-index`.
- **Proposed Procedure**: List every action of `scripts/viewer.sh` in the recipe comment, or point it at the script's
  header.
- **Expected Benefit**: `just --list` names the evidence source command an agent may need to run by hand.
- **Cost & Risk**: One comment line; none.
- **Attempted**: Hypothesis; `justfile` was outside the unit's write scope.

## Evidence

```text
justfile: "# Frontend of devkit-viewer (needs Node): install, lint, check, test, or build (the committed page)"
scripts/viewer.sh: action=${1:?Expected an action: install, lint, check, test, contract-index, probe or build}
```

## Resolution

- **Disposition**: Session fix (justfile): the `viewer` recipe comment lists every action `scripts/viewer.sh` accepts (install, lint, check, test, contract-index, probe DIR, build), confirmed in `just --list`; rules check passes.
