---
id: FB-override-list-does-not-mark-orphaned-overrides
title: "devkit override list does not show which overrides are orphaned"
scope: repo
kind: suggestion
category: missing-capability
target: devkit override list
origin: agent
severity: noise
recurring: false
status: open
created_at: 2026-12-07
---

# [FB-override-list-does-not-mark-orphaned-overrides] devkit override list does not show which overrides are orphaned

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: The new `OVERRIDE_ORPHANED` sync warning names `uv run devkit override list` as its `[FIX]`.
  `override list` prints `bundle`, `asset`, `kind`, `relative_path` and `drift_detected` per override; an orphaned
  override shows `drift_detected: false`, like an override with no drift. Only the warning's message and
  `[DETAIL]` lines tell which overrides are orphaned.
- **Proposed Procedure**: Add a field such as `orphaned: true` (or `current_upstream: null`) to `override list`
  entries whose asset no installed bundle ships, computed by the same `installed_asset` lookup the warning uses.
- **Expected Benefit**: The command the warning points to answers which overrides to move or drop without
  re-reading the warning.
- **Cost & Risk**: An added JSON field on a published command output; additive, so existing readers keep working.
- **Attempted**: Hypothesis; left out of `SPEC-sync-orphan-override-notice`, whose agreed scope is the sync notice.

## Diagnostic Details

- **Reproduction**: `test_override_orphaned.py` project of AC-01, then `uv run devkit override list`.
- **Expected / Actual**: Expected a marker on `a:helper`; actual `drift_detected: false` only.
- **Versions**: worktree head of `SPEC-sync-orphan-override-notice`.
- **Conditions**: An override record kept for an asset its bundle no longer ships.
- **Workarounds Attempted**: The warning message lists the orphaned selectors.
- **Related Assets**: `OverrideStatus.to_dict` in `models/results.py`; `CAP-DIST-workspace-ownership` §3.

## Evidence

```text
models/results.py OverrideStatus.to_dict: bundle, asset, kind, relative_path, drift_detected (no current digest).
```
