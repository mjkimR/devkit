---
id: FB-in-planning-error-docstring-omits-target-docs
title: The ProposalInPlanningError docstring omits new --with-target-docs
scope: repo
kind: change-request
category: docs-mismatch
target: packages/devkit-spec/src/devkit_spec/base/errors.py
origin: agent
severity: noise
recurring: false
status: open
created_at: 2026-12-11
---

# [FB-in-planning-error-docstring-omits-target-docs] The ProposalInPlanningError docstring omits new --with-target-docs

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: The class docstring lists the writes `ProposalInPlanningError` refuses as `padr` and
  `new --decomposed-from`. `SPEC-feedback-followups` made `new --with-target-docs` on an existing bundle raise it too
  (`CAP-DLV-proposal-authoring` §4.4); `base/errors.py` was outside that spec's write scope.
- **Proposed Procedure**: Add `new --with-target-docs` on an existing bundle to the list of refused writes.
- **Expected Benefit**: A maintainer reading the error class finds every command that raises it.
- **Cost & Risk**: Docstring only; no behavior change.
- **Attempted**: Hypothesis; reported by the T-03 implementer of `SPEC-feedback-followups`.

## Evidence

```text
packages/devkit-spec/src/devkit_spec/base/errors.py:150: "a write it refuses (``padr``, ``new --decomposed-from``) exits ``2``."
packages/devkit-spec/src/devkit_spec/features/proposals/usecases/scaffold.py: _add_target_docs calls _require_not_in_planning
```
