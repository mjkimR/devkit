---
id: PLAN-staged-rules-ignored-receipt
spec: SPEC-staged-rules-ignored-receipt
---

# [PLAN-staged-rules-ignored-receipt] Staged rules gate keeps an ignored installation receipt

## 1. Constitution & Invariant Review

None needs an ADR. `CAP-GOV-evaluation-lifecycle` §6 says the receipt is read from the snapshot so that policy must
be staged; that reasoning assumes the receipt can be staged. An ignored receipt can never be part of a Git tree, so
the working tree is the only installation record; the snapshot still pins it for every other case. The receipt
stays documented as Git-tracked in `CAP-DIST-workspace-ownership`; this change makes an ignored one usable without
recommending it. Searched `docs/architecture/` for `snapshot`, `materializ`, `installation.json` and `receipt`:
`ARCH-05-2-components`, `ARCH-05-4-distribution-components`, `ARCH-06-runtime-view` and `ARCH-07-deployment` describe
receipt ownership and sync, and none states where a snapshot gate reads the receipt, so no architecture statement
changes.

## 2. Architecture Overview & Impact

- `devkit_agt.features.rules.repositories.workspace.snapshot`: new `supply_ignored_receipt(snapshot, directory) ->
  bool`. When the snapshot holds no `.devkit/installation.json` and Git lists the working tree's receipt as an
  ignored untracked file (`git ls-files --others --ignored --exclude-standard` against the snapshot's index: the
  commit index for a staged snapshot, Git's own index otherwise), it copies the receipt's bytes into the materialized
  directory and returns `True`. A symlinked receipt is copied by content when the link resolves to a regular file inside the work tree, as
  the receipt reader follows it in place; any other non-regular receipt is not copied. Otherwise it writes nothing and returns `False`.
- `devkit_agt.features.rules.usecases.project.RunProjectRulesUseCase`: calls it right after
  `materialize_snapshot`, so the workspace, `resolve_managed_rules` (with `source_root` as today) and every rule that
  reads the receipt see the same installation record.
- Choice and reason: supply the file to the materialized workspace instead of adding a receipt fallback to
  `resolve_managed_rules`. Rules such as the authoring bundle's also read the receipt from the workspace root; one
  supplied file keeps them, discovery and the policy validation consistent, and leaves discovery's contract alone.
- Choice and reason: only an ignored receipt is borrowed. An untracked, non-ignored receipt is one the project
  means to commit, and `CAP-GOV-evaluation-lifecycle` §6 already requires it to be staged; borrowing it would let
  unstaged state change a gate. The same applies to both snapshot modes because both materialize the same way; a
  `--ci` checkout without a synchronized ignored receipt behaves as before.
- No new dependency or feature edge.

Design, domain and operations: unaffected beyond the capability statements below; the change touches one materialized
snapshot path and no persisted format, identity, ordering or code.

Living Spec statements to change (owner, then action):

- `CAP-GOV-evaluation-lifecycle` §6 "Materialized" receipt bullet: state the ignored-receipt source.
- `CAP-GATE-commit-gates` `rules-check` bullet: names the receipt among what the snapshot supplies; add the ignored
  case by reference to `CAP-GOV-evaluation-lifecycle`.
- `CAP-DIST-in-repo-bundles` snapshot paragraph: "the receipt committed to the snapshot" gains the ignored case.
- Module docstrings of `snapshot.py`, `project.py` and `discovery.py` that say the receipt comes from the snapshot.

## 5. Error Handling & Edge Cases

- Receipt tracked (staged, or tracked and unchanged): it is in the snapshot; nothing is supplied.
- Receipt staged for deletion with `git rm --cached` and ignored: it is untracked and ignored, so the working-tree
  receipt is supplied.
- Receipt absent from the working tree: nothing is supplied; behavior as before (no synchronized rules).
- Git failure listing ignored files: a `SnapshotError` (`RULES_SNAPSHOT_FAILED`), as for any snapshot Git call.

## 6. Verification & Test Plan

- Regression (Red, then Green): `packages/devkit/tests/integration/features/rules/engine/test_project.py`
  `test_a_materialized_snapshot_reads_an_ignored_receipt_from_the_working_tree` (AC-01, staged and `--ci`).
- Preserved: tests in the same file for a tracked receipt staged differently from the working tree (AC-02) and an
  untracked, non-ignored receipt (AC-03); the existing snapshot, discovery and gate suites.
- Checks: `just lint`, `just check`, `just test-affected`, `devkit rules check`, `devkit sync --check`,
  `git diff --check`.
