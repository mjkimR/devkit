---
id: FB-sync-silent-on-override-of-removed-asset
title: "Sync reports nothing when an override targets an asset the bundle no longer ships"
scope: repo
kind: friction
category: missing-capability
target: devkit sync
origin: agent
severity: workaround
recurring: false
status: open
created_at: 2026-12-07
---

# [FB-sync-silent-on-override-of-removed-asset] Sync reports nothing when an override targets an asset the bundle no longer ships

## 1. Friction / Question (friction, question)

- **Context**: `SPEC-generic-subagents` removed subagent assets from the `spec` and `devkit` bundles (for example
  `devkit:role-worker`, `spec:code-reviewer`) and replaced the spec ones with role files.
- **Expectation**: A project holding an override of a removed asset learns at sync time that the override no longer
  applies.
- **Actual**: `devkit sync` succeeds silently; only `devkit override list` names the orphaned override. The AC-08 move
  test had to assert on `override list` rather than a sync notice.
- **Workaround (or Interpretation Chosen)**: Documented the gap in `reconcile.md` and relied on `devkit override list`;
  a sync notice needs devkit-dist sync source, which is outside this unit's write scope.
- **Suggestion**: Emit a `notices` entry (stable code, `[ACTION]` naming `devkit override list`) when an override path
  matches no current asset of a selected bundle.

## Evidence

```text
packages/devkit-dist/tests/integration/features/distribution/test_subagent_move.py: sync exit 0 with no notice; override list names the
stale override.
```
