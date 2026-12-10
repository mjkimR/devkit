---
id: FB-relax-draft-pickup
title: Draft pickup could need fewer conditions
scope: repo
kind: suggestion
category: redundant-step
target: the spec-next skill, references/next-work.md
origin: agent
severity: noise
recurring: false
status: dismissed
created_at: 2026-12-10
---

# [FB-relax-draft-pickup] Draft pickup could need fewer conditions

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: spec-next applies its full eligibility and ordering filter before offering a queued draft.
- **Proposed Procedure**: Relax the pickup conditions the Planning of SPEC-lighter-spec-pipeline listed as held.
- **Expected Benefit**: Fewer stops or reads in spec-pipeline runs.
- **Cost & Risk**: Held by the user out of `SPEC-lighter-spec-pipeline`; the Planning of that spec did not settle
  whether the relaxation keeps every invariant it touches.
- **Attempted**: Not attempted; deferred work from the Non-Goals of `SPEC-lighter-spec-pipeline`.

## Evidence

```text
SPEC-lighter-spec-pipeline Non-Goal 4: held by the user.
```

- **Disposition**: feedback-hygiene session (user decision): dismissed; no observed failure or measured cost, the only evidence is SPEC-lighter-spec-pipeline Non-Goal 4; it names no concrete pickup condition. New evidence would be a concrete pickup step that blocked queued work.
