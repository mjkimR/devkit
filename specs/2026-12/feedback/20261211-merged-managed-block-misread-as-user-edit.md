---
id: FB-merged-managed-block-misread-as-user-edit
title: Sync reads a merged devkit-generated guidance block as a user edit
scope: repo
kind: friction
category: tool-error
target: devkit sync (packages/devkit-dist/src/devkit_dist/features/distribution/usecases/sync.py block_conflict)
origin: user
severity: blocked
recurring: false
status: open
created_at: 2026-12-11
---

# [FB-merged-managed-block-misread-as-user-edit] Sync reads a merged devkit-generated guidance block as a user edit

## 1. Friction / Question (friction, question)

- **Context**: In a consumer repository whose installation receipt is local and ignored, a branch ran `devkit sync`,
  which rewrote the devkit-managed guidance block in `AGENTS.md`. The branch was merged into the base checkout, and
  the project setup (which runs `devkit sync`) was rerun there; `devkit remove <bundle>` was also run.
- **Expectation**: The block in the base checkout is exactly what devkit generated on the branch, so sync treats it
  as devkit-owned and updates or keeps it without a conflict.
- **Actual**: `devkit sync` and `devkit remove <bundle>` stop with `SYNC_CONFLICT` "user-modified guidance block:
  AGENTS.md". The base checkout's ignored receipt still records the digest of the block from before the merge;
  `block_conflict` compares the block only with that recorded digest, and consults the desired rendering only when
  no digest is recorded.
- **Workaround (or Interpretation Chosen)**: The user must decide on the conflict (restore the block to the old
  version and resync) although no user edit exists.
- **Suggestion**: Before reporting `modified`, also accept a block whose normalized content equals the rendering the
  sync is about to write (and, if cheap, the rendering for the current receipt's selection); then adopt it and
  record its digest. Only content matching no devkit rendering is a user edit.

## Diagnostic Details

- **Reproduction**: On `dev-<slug>`, change the selection so the guidance block changes and run `devkit sync`;
  merge `dev-<slug>` into the base checkout whose ignored receipt holds the old block digest; run `devkit sync` (or
  `devkit remove <bundle>`) in the base checkout.
- **Expected / Actual**: Expected no conflict; actual `SYNC_CONFLICT` "user-modified guidance block: AGENTS.md".
- **Versions**: revision 1e8142848 (main); the consumer's installed devkit version is unknown.
- **Conditions**: Receipt not tracked by Git (local ignored receipt), so a merge carries the block but not its
  recorded digest; adaptive-dev consumer repository (`<consumer>`).
- **Workarounds Attempted**: not attempted here.
- **Related Assets**: `packages/devkit-dist/src/devkit_dist/features/distribution/usecases/sync.py`
  (`block_conflict`, `BLOCK_CONFLICTS`); `packages/devkit-dist/tests/integration/features/distribution/test_guidance_block.py`;
  `CAP-DIST-sync-and-transactions`; related open record `FB-sync-fix-says-commit-an-ignored-receipt` (different
  symptom, same ignored-receipt condition).

## Evidence

```text
sync.py block_conflict(existing, recorded, desired):
    if recorded is not None:
        return "modified" if guidance_block.digest(existing) != recorded else None
    if desired is None or guidance_block.normalize(existing) == desired:
        return None
    return "unowned"
-> with a recorded digest, the desired rendering is never compared.
Consumer: after merging a branch that rewrote the AGENTS.md devkit block into the base checkout and rerunning
setup, sync reported SYNC_CONFLICT "user-modified guidance block: AGENTS.md".
```
