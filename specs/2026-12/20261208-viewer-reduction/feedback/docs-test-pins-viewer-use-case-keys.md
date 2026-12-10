---
id: FB-docs-test-pins-viewer-use-case-keys
title: A devkit-docs test pins the viewer use cases' step and extension keys
scope: repo
kind: friction
category: instruction-conflict
target: packages/devkit-docs/tests/integration/features/governance/test_ux_repository_usecases.py
origin: agent
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-08
---

# [FB-docs-test-pins-viewer-use-case-keys] A devkit-docs test pins the viewer use cases' step and extension keys

## 1. Friction / Question (friction, question)

- **Context**: Rewriting `UC-read-formal-document` to the kept viewer flow and retiring `UC-read-decision-supersession`.
- **Expectation**: A viewer Living Spec change is verified by the docs rules and the viewer's own tests.
- **Actual**: A devkit-docs integration test hard-codes the screens per step key of two viewer use cases; renaming
  extension `2a` to `1a` failed `just test-affected` in another package's test tree, which the unit could not edit.
- **Workaround (or Interpretation Chosen)**: The use case keeps extension key `2a` (attached to step 2).
- **Suggestion**: Pin parser behavior with fixtures instead of the repository's current viewer use cases, or derive
  the expected screens from the document itself.

## Diagnostic Details

- **Reproduction**: Rename an extension key of `UC-read-formal-document` and run that test.
- **Expected / Actual**: Expected pass; actual AssertionError on the key set.
- **Versions**: dev-viewer-reduction head.
- **Conditions**: The test also keeps an `UC-read-decision-supersession` branch that no longer runs after retirement.
- **Workarounds Attempted**: Kept the old key; test passes.
- **Related Assets**: `UC-read-formal-document`, `UX-browse-formal-documents`.

## Evidence

```text
FAILED test_ux_repository_usecases.py::test_every_use_case_of_this_repository_parses
Left contains 1 more item: {'1a': ...}; Right contains 1 more item: {'2a': ...}
```

## Disposition

- **Disposition**: dev-repo-hygiene-fixes
  (`packages/devkit-docs/tests/integration/features/governance/test_ux_repository_usecases.py`): the per-use-case
  screen pins and the dead `UC-read-decision-supersession` branch are gone; a fixture use case pins step and
  extension keys (`1a`, `2a`, `2b`, `*a`), their cited screens and resume targets, and the repository-wide test only
  checks that every use case parses; verified by `test_steps_and_extension_keys_carry_the_screens_their_lines_cite`
  and `test_every_use_case_of_this_repository_parses`.
