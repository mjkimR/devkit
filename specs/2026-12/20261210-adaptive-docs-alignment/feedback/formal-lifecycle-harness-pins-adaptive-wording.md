---
id: FB-formal-lifecycle-harness-pins-adaptive-wording
title: The devkit-docs formal lifecycle harness pins adaptive-dev guide wording
scope: repo
kind: friction
category: other
target: packages/devkit-docs/tests/support/docs_support/formal_lifecycle.py
origin: agent
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-10
---

# [FB-formal-lifecycle-harness-pins-adaptive-wording] The devkit-docs formal lifecycle harness pins adaptive-dev guide wording

Test ownership: a shared harness in one package pins guide text owned by another package.

## 1. Friction / Question (friction, question)

- **Context**: Replacing the restated formal procedures in the adaptive-dev `references/documents.md` with pointers to
  the docs bundle owners.
- **Expectation**: Tests that pin a bundle's wording live with that bundle and change in the same commit as the text.
- **Actual**: `formal_template` in the devkit-docs test support asserts that the installed adaptive guide contains
  "Reclassify" and "obsolete DESIGN entrypoints"; the adaptive e2e failed after the rewrite, and the harness sits
  outside the adaptive unit's write scope.
- **Workaround (or Interpretation Chosen)**: The new adaptive text keeps both tokens in true sentences
  ("Reclassify or retire without ADR fields", "such as obsolete DESIGN entrypoints a source deletion leaves").
- **Suggestion**: Let the harness assert a per-approach token the caller passes (for adaptive-dev, the
  `living-spec-writing` pointer), or move the guide assertion into each approach's own e2e module.

## Diagnostic Details

- **Reproduction**: Remove "obsolete DESIGN entrypoints" from the adaptive documents reference and run the adaptive-dev
  formal lifecycle e2e.
- **Expected / Actual**: Expected the adaptive tests to own the assertion; actual AssertionError at
  `formal_lifecycle.py:275`.
- **Versions**: worktree head of `SPEC-adaptive-docs-alignment`.
- **Conditions**: not applicable.
- **Workarounds Attempted**: Kept both tokens in the rewritten text; passed.
- **Related Assets**: `packages/devkit-adaptive/tests/e2e/bundles/adaptive_dev/test_formal_document_lifecycle_scenarios.py`.

## Evidence

```text
formal_lifecycle.py:274  guide = (root / ".devkit/managed" / GUIDES[approach]).read_text()
formal_lifecycle.py:275  assert "Reclassify" in guide and "obsolete DESIGN entrypoints" in guide
ERROR test_composed_formal_maintenance[designs-DESIGN-design-docs] (AssertionError)
```

## Disposition

- **Disposition**: dev-adaptive-docs-followups (`packages/devkit-docs/tests/support/docs_support/formal_lifecycle.py`,
  `packages/devkit-adaptive/tests/e2e/bundles/adaptive_dev/test_formal_document_lifecycle_scenarios.py`,
  `packages/devkit-spec/tests/e2e/bundles/spec/test_formal_document_lifecycle_scenarios.py`): the shared harness
  asserts only the installed docs-owned `living-spec-writing`; each approach's e2e module asserts its own installed
  guide; verified by both formal lifecycle e2e modules passing.
