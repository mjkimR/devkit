---
id: FB-worker-continue-on-sync-drift
title: A development worker could continue on sync check drift instead of stopping
scope: repo
kind: suggestion
category: redundant-step
target: the development-worker contract, sync_start check
origin: agent
severity: noise
recurring: false
status: dismissed
created_at: 2026-12-10
---

# [FB-worker-continue-on-sync-drift] A development worker could continue on sync check drift instead of stopping

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: A nonzero `devkit sync --check` before the first edit is a problem that stops the worker.
- **Proposed Procedure**: Let the worker continue when the drift is outside its write scope, recording it as an assumption.
- **Expected Benefit**: Fewer stops or reads in spec-pipeline runs.
- **Cost & Risk**: Held by the user out of `SPEC-lighter-spec-pipeline`; the Planning of that spec did not settle
  whether the relaxation keeps every invariant it touches.
- **Attempted**: Not attempted; deferred work from the Non-Goals of `SPEC-lighter-spec-pipeline`.

## Evidence

```text
SPEC-lighter-spec-pipeline Non-Goal 4: held by the user.
```

- **Disposition**: feedback-hygiene session (user decision): dismissed; no observed failure or measured cost, the only evidence is SPEC-lighter-spec-pipeline Non-Goal 4, and applying it risks drift entering a returned change. New evidence would be a real worker stop on `sync --check` drift outside its write scope.
