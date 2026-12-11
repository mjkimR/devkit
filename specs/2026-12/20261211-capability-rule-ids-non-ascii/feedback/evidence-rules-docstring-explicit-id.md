---
id: FB-evidence-rules-docstring-explicit-id
title: The evidence report's rule filter docstring omits malformed explicit rule IDs
scope: repo
kind: change-request
category: docs-mismatch
target: packages/devkit-docs/src/devkit_docs/features/evidence/usecases/report.py
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-11
---

# [FB-evidence-rules-docstring-explicit-id] The evidence report's rule filter docstring omits malformed explicit rule IDs

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: the `_rules` docstring in the evidence report use case says "a rule whose name yields no slug
  has none". Since `SPEC-capability-rule-ids-non-ascii`, a rule also has no ID when its explicit `{#...}` suffix is
  malformed.
- **Proposed Procedure**: reword it to "a rule without a valid ID (a name yielding no slug without an explicit ID, or
  a malformed explicit ID) has none".
- **Expected Benefit**: a reader of the evidence feature sees the current rule ID contract.
- **Cost & Risk**: docstring-only; no behavior or test change.
- **Attempted**: not attempted; the file lies outside the unit's declared boundaries.

## Diagnostic Details

- **Reproduction**: read the docstring of `_rules` in the target file.
- **Expected / Actual**: the docstring names both causes / it names only the name-derived cause.
- **Versions**: branch `dev-capability-rule-ids-non-ascii`.
- **Conditions**: not applicable.
- **Workarounds Attempted**: not applicable.
- **Related Assets**: `CAP-DOCS-document-model#explicit-rule-id`.

## Evidence

```text
report.py:172  """The rules of a capability that have an ID (a rule whose name yields no slug has none)."""
```

## Disposition

- **Disposition (resolved)**: session change to `packages/devkit-docs/src/devkit_docs/features/evidence/usecases/report.py`:
  the `_rules` docstring now names both causes of a missing ID, a malformed explicit ID and a name yielding no slug
  without an explicit ID. Docstring only; verified by lint and type checks.
