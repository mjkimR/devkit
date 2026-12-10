---
id: FB-narrow-planned-marker-inspection
title: Planned-marker inspection at reconcile could cover fewer documents
scope: repo
kind: suggestion
category: redundant-step
target: the spec-sync skill, Planned direction step
origin: agent
severity: noise
recurring: false
status: dismissed
created_at: 2026-12-10
---

# [FB-narrow-planned-marker-inspection] Planned-marker inspection at reconcile could cover fewer documents

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: spec-sync inspects every [planned] rule and status: planned document in each reconcile target.
- **Proposed Procedure**: Inspect only the planned rules and documents the change could deliver.
- **Expected Benefit**: Fewer stops or reads in spec-pipeline runs.
- **Cost & Risk**: Held by the user out of `SPEC-lighter-spec-pipeline`; the Planning of that spec did not settle
  whether the relaxation keeps every invariant it touches.
- **Attempted**: Not attempted; deferred work from the Non-Goals of `SPEC-lighter-spec-pipeline`.

## Evidence

```text
SPEC-lighter-spec-pipeline Non-Goal 4: held by the user.
```

- **Disposition**: feedback-hygiene session (user decision): dismissed; no observed failure or measured cost, the only evidence is SPEC-lighter-spec-pipeline Non-Goal 4, and applying it risks a delivered `[planned]` marker staying. New evidence would be a measured cost of full `[planned]` inspection in spec-sync.
