---
id: FB-wave-leaf-checks-see-sibling-bundle-edits
title: Wave leaf exit checks that sync bundles fail while sibling leaves edit bundle sources in the shared checkout
scope: repo
kind: friction
category: other
target: packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-orchestrate/SKILL.md
origin: agent
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-08
---

# [FB-wave-leaf-checks-see-sibling-bundle-edits] Wave leaf exit checks that sync bundles fail while sibling leaves edit bundle sources in the shared checkout

## 1. Friction / Question (friction, question)

Nature: a cross-leaf interference that the wave procedure's disjoint write scopes do not cover.

- **Context**: Wave 2 of SPEC-test-sweep ran 14 leaves concurrently in one checkout. Several leaves edited rule tests
  under `packages/*/src/*/bundles/*/bundle/rules/*/tests/`, while two other leaves ran their exit checks on spec
  delivery tests that create a handoff worktree and run `devkit sync --locked` from the shared bundle sources.
- **Expectation**: "Waves within one activity" step 2 makes leaf write scopes disjoint, so a leaf's exit check sees
  only its own changes plus a stable remainder.
- **Actual**: The handoff tests read bundle sources at run time. Sibling edits changed those sources while they ran,
  so the leaves' baseline and exit runs failed with `WORKTREE_SYNC_FAILED` / `RECEIPT_STALE` and a varying count
  (1 failure, then 3; 5 in another file). Each passed on rerun with unchanged files.
- **Workaround (or Interpretation Chosen)**: The leaves reran their checks. The orchestrator's quiet-tree tier and
  the final runs were the authoritative results.
- **Suggestion**: In step 2's output-collision analysis, treat a leaf whose checks read shipped bundle sources (a
  sync, a handoff, an installed-consumer build) as reading every bundle source path. Serialize it against leaves
  that write bundle sources, or tell leaves that such failures are expected noise to rerun once the writers stop.

## Diagnostic Details

- **Reproduction**: Concurrent edit of any bundle rule test while running
  `packages/devkit-spec/tests/e2e/features/delivery/test_integration.py` or
  `packages/devkit-spec/tests/integration/features/delivery/test_handoff_commit.py`.
- **Expected / Actual**: stable pass expected; failures in the sync step that vary from run to run.
- **Versions**: worktree of SPEC-test-sweep on base 144d24b6a.
- **Conditions**: one shared checkout, many leaves, bundle sources edited by some leaves.
- **Workarounds Attempted**: rerun; passed on a quiet tree.
- **Related Assets**: `spec-orchestrate` "Waves within one activity" steps 2 and 3.

## Evidence

```text
T-23 leaf: before-change failures from WORKTREE_SYNC_FAILED / RECEIPT_STALE, 1 then 3 with unchanged files; passed after siblings stopped
T-22 leaf: first serial run of the unchanged file had 5 status == "handed_off" failures; rerun 23 passed
```

- **Disposition**: dev-spec-guidance-hygiene (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-orchestrate/references/waves.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/roles/implementer.md`): a leaf check that reads bundle sources (sync, handoff) counts as reading every bundle source path; its failures while sibling bundle writers run are rerun noise, not a serialization trigger, and the orchestrator's step 5 tier stays authoritative; verified by review of the diff.
