---
id: FB-dist-test-docstring-names-docs-bundle
title: A devkit-dist test docstring still places the generic subagents in the docs bundle
scope: repo
kind: change-request
category: docs-mismatch
target: packages/devkit-dist/tests/integration/features/distribution/test_guide_bundle.py
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-11
---

# [FB-dist-test-docstring-names-docs-bundle] A devkit-dist test docstring still places the generic subagents in the docs bundle

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: The module docstring says the generic development subagents ship in devkit-docs' `docs`
  bundle; after `SPEC-essential-package` they ship in the `essential` bundle (`ADR-essential-delegation-package`).
  The file was outside that spec's write scope.
- **Proposed Procedure**: Name the `essential` bundle (devkit-essential) in the docstring.
- **Expected Benefit**: Maintainers learn the right owning bundle.
- **Cost & Risk**: Docstring only; no behavior change.
- **Attempted**: Hypothesis; found by the `SPEC-essential-package` code review round 1 drift lens.

## Evidence

```text
packages/devkit-dist/tests/integration/features/distribution/test_guide_bundle.py:4-6:
"The generic development subagents, ``role-worker`` among them, ship in devkit-docs' ``docs`` bundle"
```

## Disposition

- **Disposition (resolved)**: `SPEC-feedback-followups` (AC-01) rewrites the module docstring of `test_guide_bundle.py` to place the generic development subagents in devkit-essential's `essential` bundle (`ADR-essential-delegation-package`). Verified by the AC-01 `rg` check (0 matches of the old wording), the file's 14 passing tests and code review round 1.
