---
id: FB-override-lifecycle-domain-omits-orphaned-warning
title: "DOMAIN-override-lifecycle does not name the OVERRIDE_ORPHANED sync warning"
scope: repo
kind: change-request
category: docs-mismatch
target: DOMAIN-override-lifecycle
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-07
---

# [FB-override-lifecycle-domain-omits-orphaned-warning] DOMAIN-override-lifecycle does not name the OVERRIDE_ORPHANED sync warning

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: `SPEC-sync-orphan-override-notice` added the `OVERRIDE_ORPHANED` warning to
  `CAP-DIST-workspace-ownership` §3 Reconciliation. The "Asset removed or renamed upstream, or bundle not installed"
  row of `DOMAIN-override-lifecycle` still says only that the record is kept and `override list` shows it; its
  update trigger names a new override code in §3. The domain document was outside that unit's write scope.
- **Proposed Procedure**: Add to that row that every sync reports such kept records in one `OVERRIDE_ORPHANED`
  warning (`[FIX]` `uv run devkit override list`), and mention it in the closing paragraph beside `ORPHAN_LEFT` as a
  warning about records, not files.
- **Expected Benefit**: The domain map names every override code the capability defines, as its update trigger asks.
- **Cost & Risk**: One table cell and one sentence; the existing text stays true meanwhile.
- **Attempted**: Not edited; the payload denied `docs/domain/`.

## Diagnostic Details

- **Reproduction**: Read the named row of `DOMAIN-override-lifecycle` against `CAP-DIST-workspace-ownership` §3.
- **Expected / Actual**: Expected the row to name `OVERRIDE_ORPHANED`; actual it names no sync warning.
- **Versions**: worktree head of `SPEC-sync-orphan-override-notice`.
- **Conditions**: not applicable.
- **Workarounds Attempted**: Handed off instead of edited (write scope).
- **Related Assets**: `DOMAIN-override-lifecycle`, `CAP-DIST-workspace-ownership`.

## Evidence

```text
docs/domain/distribution/DOMAIN-override-lifecycle.md: row "Asset removed or renamed upstream, or bundle not
installed" names no sync warning; "Update triggers": "CAP-DIST-workspace-ownership §3 adds ... an override ... code".
```

## Disposition

- **Disposition**: Resolved directly by `SPEC-override-list-orphaned`. The `DOMAIN-override-lifecycle` row "Asset
  removed or renamed upstream, or bundle not installed" names the `OVERRIDE_ORPHANED` warning (`[FIX]`
  `uv run devkit override list`) and the `orphaned: true` marker, and the closing paragraph names
  `OVERRIDE_ORPHANED` beside `ORPHAN_LEFT` as a warning about records, never files.
- **Verification**: code review of AC-04 (`envelopes/review-01.yaml` of that spec) and its reconcile check.
