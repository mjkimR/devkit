---
id: FB-session-work-for-a-claimed-draft
title: Two decisions differ on session work for a draft whose plan branch exists
scope: repo
kind: question
category: instruction-conflict
target: INV-request-ownership
origin: agent
severity: workaround
recurring: false
status: open
created_at: 2026-12-26
---

# [FB-session-work-for-a-claimed-draft] Two decisions differ on session work for a draft whose plan branch exists

## 1. Friction / Question (friction, question)

- **Context**: A review compared the model of `INV-request-ownership` with the decisions behind it.
- **Expectation**: One answer to whether the user can have a draft done as a `session` while a `plan-<slug>` branch claims it.
- **Actual**: `ADR-request-ownership-cases` clause 5 lets the user order this from another task's session after one confirmation
  that shows the owner. Only a claimed draft has an owner. `ADR-delivery-classification` requires that no local or fetched
  `plan-<slug>` exists, and `devkit spec proposal check` refuses while it does. `INV-request-ownership#session-reclassification`
  cites those conditions, while the model allows the change for a claimed draft.
- **Workaround (or Interpretation Chosen)**: Rules, model and command stay as they are. Until this is decided the command refuses,
  so the draft keeps its normal route or its plan branch is discarded first.
- **Suggestion**: Let the confirmed order also discard the claiming plan branch, as a rejection does, and then delete the draft.
  This keeps the outcome of the newer decision and the condition of the older one. It needs one sentence in
  `INV-request-ownership#session-reclassification`, the procedure in the Backlog guidance and a model run. The alternative is
  to refuse the order for a claimed draft, in the rule `INV-request-ownership#ordered-change` and in the model.

## Evidence

```text
Decisions.tla: sessionReclass_otherOrdered_confirmed, state DraftClaimed -> Allow({"Disposed"}, ...)
ADR-delivery-classification: "the draft is `status: draft` with no local or fetched `plan-<slug>`"
```
