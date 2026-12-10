---
id: FB-rules-test-reads-managed-copy-in-waves
title: devkit rules test runs the managed rule tests, so a wave leaf cannot run its new rule tests
scope: repo
kind: friction
category: tool-error
target: devkit rules test
origin: agent
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-10
---

# [FB-rules-test-reads-managed-copy-in-waves] devkit rules test runs the managed rule tests, so a wave leaf cannot run its new rule tests

## 1. Friction / Question (friction, question)

- **Context**: A wave leaf of `SPEC-lighter-spec-pipeline` added tests to a bundle rule folder and ran its exit check
  `devkit rules test RULE-reconcile-contract`.
- **Expectation**: The exit check runs the rule's tests as the leaf wrote them.
- **Actual**: The command ran `.devkit/managed/spec/rules/reconcile_contract/tests`, the copy from the last sync; leaves
  must not run `devkit sync`, so the new tests ran only after the orchestrator's sync.
- **Workaround (or Interpretation Chosen)**: The leaf ran the source test file with pytest; the orchestrator reran
  `devkit rules test` after syncing.
- **Suggestion**: Let `devkit rules test` run a source-bundle rule's own tests in the authoring repository, or have
  the `spec-tasks` exit-check guidance name the source test path for a wave leaf.

## Evidence

```text
[RULE_TEST: RULE-reconcile-contract tests=.devkit/managed/spec/rules/reconcile_contract/tests result=passed]
```

## Disposition

- **Disposition (resolved)**: session change to
  `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-tasks/SKILL.md` (Opt-in waves): a wave task
  that edits a source-bundle rule names pytest on the rule's source `tests/` directory as its `_Exit-Check:` and runs
  `devkit rules test` after the orchestrator's sync; the CLI is unchanged. Verified by
  `pytest packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules/reconcile_contract/tests` (41 passed).
