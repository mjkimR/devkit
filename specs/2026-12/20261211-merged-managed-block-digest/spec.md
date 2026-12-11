---
id: SPEC-merged-managed-block-digest
title: Accept a merged managed guidance block that matches a devkit rendering
summary: Sync, remove and status treat a recorded guidance block whose digest differs but whose content equals this run's or the plain sync rendering as devkit-owned, not a user edit.
status: in-progress
created: 2026-12-11
related_capabilities: [CAP-DIST-workspace-ownership]
related_usecases: []
workflow: sdd-spec-bugfix
---

# [SPEC-merged-managed-block-digest] Accept a merged managed guidance block that matches a devkit rendering

## 1. Problem Statement & Motivation

A consumer whose installation receipt is Git-ignored (a supported setup) merges a branch whose `devkit sync` rewrote
the managed guidance block in `AGENTS.md`. The merge carries the new block but not its digest, so the base
checkout's receipt still records the old digest. `devkit sync` and `devkit remove <bundle>` then stop with
`SYNC_CONFLICT` "user-modified guidance block: AGENTS.md" although nobody edited the block, and the fix text sends
the user to `git checkout -- AGENTS.md`, which would discard the merged block.

## 2. Defect Characterization

- **Current behavior**: `block_conflict` in
  `packages/devkit-dist/src/devkit_dist/features/distribution/usecases/sync.py` returns `modified` whenever a digest
  is recorded and the block's digest differs from it; it consults the rendering the sync writes only when no digest
  is recorded. `status` (`_block_state` in `status.py`) applies the same rule and reports `modified`. Evidence:
  `FB-merged-managed-block-misread-as-user-edit`.
- **Expected behavior and its basis**: a block whose normalized content equals a devkit rendering is devkit-owned,
  not a user edit, as a managed file identical to the desired content is (`CAP-DIST-workspace-ownership` §5) and an
  unrecorded block exactly the one sync writes is (§6). With a recorded digest that differs, sync raises no conflict
  when the block equals the block this run writes, or the block a plain `devkit sync` would write from the
  configuration's own selection (no one-run `presets` or `deselect`), and records the digest of the block it
  writes. `status` reports no `modified` state where sync would raise no conflict.
- **Behavior to preserve**: a hand-edited block matching no devkit rendering still aborts the sync before any write
  (`test_hand_edited_block_blocks_all_writes`); an unowned block is adopted only when identical to the block sync
  writes (`test_unowned_or_malformed_block_is_rejected`); the opt-out path removes only a block whose digest still
  matches (`test_opt_out_leaves_an_edited_block_with_a_warning`); a block matching its recorded digest needs no
  extra planning.
- **Reproduction conditions**: in a consumer checkout, sync with one preset, then write into `AGENTS.md` the block a
  sync of a different preset renders (what a merge of a branch that changed the selection brings) and change the
  configuration to that preset, keeping the receipt; run `devkit sync`. For the remove case, select two bundles,
  write the block their sync renders while the receipt records an older block, then run `devkit remove <bundle>`.

## 3. Non-Goals

1. **Scope Excluded**: accepting a block that matches the rendering of the receipt's recorded selection. Rationale:
   the receipt's selection is audit-only and is not an input that decides ownership.
2. **Scope Excluded**: version skew between the branch's and the base's renderings (a merged block rendered by a
   different devkit or bundle version stays a `modified` conflict).

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] A merged block identical to this run's rendering is adopted
- **Given** a receipt recording the digest of an older block, and an `AGENTS.md` block equal to the block a sync of
  the current configuration writes
- **When** `devkit sync` runs
- **Then** it raises no conflict, leaves `AGENTS.md` unchanged and records the digest of that block in the receipt

### [AC-02] Remove after such a merge succeeds
- **Given** a receipt recording the digest of an older block, and an `AGENTS.md` block equal to the block a plain
  sync of the configuration's selection writes
- **When** `devkit remove <bundle>` runs for one selected bundle
- **Then** it raises no conflict, rewrites the block for the remaining selection and records that block's digest

### [AC-03] Status agrees with sync
- **Given** the AC-01 checkout before the sync
- **When** `devkit status` runs
- **Then** it reports no `modified` guidance block conflict

### [AC-04] A hand-edited block still blocks every write
- **Given** a recorded block edited by hand so that it matches no devkit rendering
- **When** `devkit sync` runs
- **Then** it aborts with `SYNC_CONFLICT` "user-modified guidance block: AGENTS.md" before any write, and the fix
  text no longer recommends only `git checkout -- AGENTS.md`

## Source feedback

- `FB-merged-managed-block-misread-as-user-edit`: the whole item (sync, remove and status adoption of a merged
  identical block, the `modified` fix text, and the capability wording).
