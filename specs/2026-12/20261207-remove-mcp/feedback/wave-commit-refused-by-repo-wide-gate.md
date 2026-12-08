---
id: FB-wave-commit-refused-by-repo-wide-gate
title: The commit gate refuses a green wave commit whose repository-wide rules only a later wave satisfies
scope: repo
kind: friction
category: instruction-conflict
target: spec-orchestrate skill, Waves within one activity, step 6
origin: agent
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-07
---

# [FB-wave-commit-refused-by-repo-wide-gate] The commit gate refuses a green wave commit whose repository-wide rules only a later wave satisfies

## 1. Friction / Question (friction, question)

- **Context**: A removal unit split into wave 1 (delete a package and remove its architecture layer from the
  repository's own rules) and wave 2 (delete the modules in other packages that still used that layer).
- **Expectation**: Step 6 of "Waves within one activity" says to commit a green handoff with its verified source
  before releasing dependents.
- **Actual**: Wave 1's own exit checks passed, but the commit gate runs the repository-wide architecture rule, which
  reported modules that only wave 2 deletes; the commit was refused. Only the emergency commit may skip the gate.
- **Workaround (or Interpretation Chosen)**: Released wave 2 on the uncommitted wave 1 tree and committed both waves
  together, recording the deviation in the wave 2 handoff.
- **Suggestion**: State in the wave procedure what to do when the commit gate refuses an intermediate wave because of
  repository-wide rules (for example, allow releasing dependents on a verified uncommitted tree and committing the
  waves together), or advise ordering waves so each one leaves the repository-wide rules passing.

## Diagnostic Details

- **Reproduction**: Wave 1 removed the `mcp` layer from the architecture rule while `features/shared/mcp.py` still
  existed in another package; `git commit` refused with `RULE-architecture` violations in that package.
- **Expected / Actual**: Expected a green wave commit; got a gate refusal on files outside the wave.
- **Versions**: repository head at the time of `SPEC-remove-mcp`.
- **Conditions**: local worktree, wave graph with two waves.
- **Workarounds Attempted**: combined commit after wave 2 (succeeded).
- **Related Assets**: `.devkit/managed/spec/skills/spec-orchestrate/SKILL.md`, commit gate, `RULE-architecture`.

## Evidence

```text
[DETAIL] RULE-architecture packages/devkit-dist/src/devkit_dist/features/shared/mcp.py:9: cross-feature import bypasses public API: devkit_dist.features.project.usecases.invocation
```

## Disposition

Resolved by `SPEC-wave-verification-tiers`. `spec-tasks` now orders a breaking change as add, migrate callers, remove,
so every wave boundary stays rule-clean, and merges the waves when no order does; a red handoff admits failing tests
only, so lint, type, rule, sync and generated failures always hold the wave. Verified by
`packages/devkit-spec/tests/integration/bundles/spec/test_wave_dispatch_guidance.py`, the unit's review and `just
test-affected`.
