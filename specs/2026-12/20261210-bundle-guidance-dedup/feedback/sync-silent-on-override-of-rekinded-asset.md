---
id: FB-sync-silent-on-override-of-rekinded-asset
title: Sync drops an override without notice when its asset changes kind
scope: repo
kind: change-request
category: missing-capability
target: packages/devkit-dist/src/devkit_dist/features/distribution/services/installation/overrides.py
origin: agent
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-10
---

# [FB-sync-silent-on-override-of-rekinded-asset] Sync drops an override without notice when its asset changes kind

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: Orphaned-override detection keys on the asset ID. When a bundle keeps an asset ID but changes
  its kind (here `devkit:content-snapshot` from instruction to playbook), sync drops the override record from the
  receipt, applies the upstream body and leaves the old override file in place, with no notice or drift entry.
- **Proposed Procedure**: Treat an override whose recorded kind or relative path no longer matches the shipped asset
  as orphaned, and report it with the existing `OVERRIDE_ORPHANED` notice and its fix (`devkit override remove`, then
  recreate).
- **Expected Benefit**: A consumer's adaptation never stops applying silently on upgrade.
- **Cost & Risk**: Small change in orphan detection; existing removed-asset reporting stays.
- **Attempted**: Reproduced by a review probe in `SPEC-bundle-guidance-dedup`; not fixed (engine change outside that
  spec). Related resolved case for removed assets: `FB-sync-silent-on-override-of-removed-asset`.

## Diagnostic Details

- **Reproduction**: Bundle with instruction asset `snap`; `devkit override create team:snap`; upgrade the bundle so
  `snap` is a playbook; `devkit sync`.
- **Expected / Actual**: Expected an orphaned-override notice; actual `notices: []`, receipt overrides `None`, the
  override file under `.devkit/overrides/team/instructions/` remains.
- **Versions**: devkit-dist at the branch head of `SPEC-bundle-guidance-dedup`.
- **Conditions**: Any asset whose kind changes while its ID stays.
- **Workarounds Attempted**: Documented migration in the plan: remove the override before upgrading and recreate it.
- **Related Assets**: `overrides.py` orphaned_overrides; `SPEC-bundle-guidance-dedup` plan section 5.

## Evidence

```text
Before upgrade: receipt overrides {'team': {'snap': {'kind': 'instruction', 'relative_path': 'instructions/snap.md'}}}
After upgrade sync: notices [], drift [], receipt overrides None, override list [], override file still present.
```

## Disposition

- **Disposition (resolved)**: `SPEC-dedup-feedback-fixes` makes every sync report an override record whose asset
  moved to another path (as a kind change from instruction to playbook does) in the existing `OVERRIDE_ORPHANED`
  warning, naming the change as `(<old kind> <old path> is now <new kind> <new path>)`; the record and its files stay,
  sync never migrates them, `override list` marks the record `orphaned: true` and `override remove` deletes its files
  (`CAP-DIST-workspace-ownership` §3 Reconciliation). Verified by
  `packages/devkit-dist/tests/integration/features/distribution/test_override_orphaned.py` (AC-01 to AC-04).
