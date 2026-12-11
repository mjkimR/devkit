---
id: PLAN-merged-managed-block-digest
spec: SPEC-merged-managed-block-digest
---

# [PLAN-merged-managed-block-digest] Accept a merged managed guidance block that matches a devkit rendering

## 1. Constitution & Invariant Review

No architecture `MUST` changes. `CAP-DIST-workspace-ownership` §6 (Ownership) gains the identical-content exemption
that §4 and §5 already give foreign and deployed files; no ADR is needed because the change aligns §6 with the
existing ownership rule instead of changing a decision. No feature edge is added: every change stays inside
`devkit_dist.features.distribution`.

## 2. Architecture Overview & Impact

- `block_conflict` (`usecases/sync.py`; AC-01, AC-02, AC-04): with a recorded digest that differs, return no
  conflict when the normalized block equals `desired` (the block this run writes) or the result of a new optional
  `plain` callable (the block a plain `devkit sync` writes from the configuration's own selection); otherwise
  `modified`. `plain` runs only after the digest and `desired` comparisons fail, so an unchanged block plans nothing
  extra. Without a recorded digest the rule is unchanged.
- `commit_locked` / `_plan_guidance_block` (AC-01, AC-02): pass a `plain` callable built from the configuration as
  read from disk before any `config_update` replaces it (so `devkit remove` compares against the pre-removal
  selection) and the previous receipt, via `planned_guidance_block`; a planning error there counts as no match. The
  existing write path then records `digest(desired)`, and writes `AGENTS.md` only when the block differs from
  `desired`.
- `_block_state` (`usecases/status.py`; AC-03): with a recorded digest, pass the planned plain block lazily as
  `plain`, so `status` reports `ok` where sync adopts the block.
- `BLOCK_CONFLICTS["modified"]` fix text (AC-04): restore the block from the commit that last wrote it, or, when the
  edit is intended, move it outside the markers; then run `devkit sync`. It no longer names only
  `git checkout -- AGENTS.md`.
- Choice: compare against the plain rendering rather than the receipt's recorded selection, because the receipt's
  selection is audit-only (spec Non-Goal 1).
- Living Spec impact: `CAP-DIST-workspace-ownership` §6 Ownership bullet. Design, domain and operations documents
  are unaffected: no structure, term or procedure changes beyond the ownership check.

## 5. Error Handling & Edge Cases

- A plain planning failure (for example a selected bundle whose package no longer loads) yields `None`, so the block
  stays `modified` (conservative).
- Line-ending differences: comparisons use `guidance_block.normalize`, as the digest does.
- The opt-out path (`guidance_block = false`) keeps comparing the digest only; it is out of scope.

## 6. Verification & Test Plan

- Regression tests (Red before the fix, Green after) in
  `packages/devkit-dist/tests/integration/features/distribution/test_guidance_block.py`: merged identical block
  (AC-01, AC-03) and remove after merge (AC-02); the fix text assertion extends
  `test_hand_edited_block_blocks_all_writes` (AC-04).
- Existing guidance block and status tests preserve the remaining behavior.
- ruff, pyright, `just test-affected`, `devkit rules check`, `devkit sync --check`.
