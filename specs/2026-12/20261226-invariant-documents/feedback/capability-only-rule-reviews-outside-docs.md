---
id: FB-capability-only-rule-reviews-outside-docs
title: Texts of other packages still name capability rules only
scope: repo
kind: change-request
category: docs-mismatch
target: the code-sweep skill
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-26
---

# [FB-capability-only-rule-reviews-outside-docs] Texts of other packages still name capability rules only

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: The docs drift reference of `code-sweep` reviews rules of capabilities only. Two comments, in
  `packages/devkit-dist/pyproject.toml` and `packages/devkit-agt/src/devkit_agt/features/rules/usecases/rule_tests.py`, call every
  contract-marked rule a capability rule.
- **Proposed Procedure**: Let the sweep cover rules of invariant documents too, and name both kinds in the comments.
- **Expected Benefit**: A sweep finds drift in moved rules.
- **Cost & Risk**: Text only.
- **Attempted**: Not edited here, because these packages lie outside the write scope of this Unit.

## Evidence

```text
bundles/devkit-essential/.../skills/code-sweep/references/docs-drift.md: "<CAP ID>"
```

- **Disposition**: SPEC-decision-system-adoption: the docs drift area reads both rule kinds and the marker texts of devkit-core, devkit-dist and devkit-agt name document rules; `test_code_sweep.py` checks the sweep.
