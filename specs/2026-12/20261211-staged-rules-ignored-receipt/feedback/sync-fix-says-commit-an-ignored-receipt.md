---
id: FB-sync-fix-says-commit-an-ignored-receipt
title: The managed-rule load fix tells an ignored-receipt project to commit the receipt
scope: repo
kind: change-request
category: docs-mismatch
target: packages/devkit/src/devkit_agt/features/rules/models/errors.py (SYNC_FIX)
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-11
---

# [FB-sync-fix-says-commit-an-ignored-receipt] The managed-rule load fix tells an ignored-receipt project to commit the receipt

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: A missing or drifted synchronized rule reports `RULES_LOAD_FAILED` with the fix "Run
  `uv run devkit sync` and commit the receipt". Since `SPEC-staged-rules-ignored-receipt`, a project that Git-ignores
  `.devkit/installation.json` reaches this message in materialized snapshot runs too, and cannot commit the file.
- **Proposed Procedure**: Word the fix so it holds for both cases, for example "Run `uv run devkit sync` (and stage
  `.devkit/installation.json` when it is tracked)", or choose the wording from whether the receipt is ignored.
- **Expected Benefit**: The advisory stays actionable in consumer projects that ignore the receipt.
- **Cost & Risk**: Tests and documents that pin the current text change; `CAP-GOV-evaluation-lifecycle` §6 quotes it.
- **Attempted**: Hypothesis; the capability text was qualified in this spec, the code message was left as a non-goal.

## Diagnostic Details

- **Reproduction**: not reproduced end to end; follows from the code path.
- **Expected / Actual**: expected an actionable fix; actual names a commit of an ignored file.
- **Versions**: devkit at the head of `dev-staged-rules-ignored-receipt`.
- **Conditions**: `.devkit/installation.json` Git-ignored; a managed rule missing or drifted; materialized snapshot.
- **Workarounds Attempted**: not attempted.
- **Related Assets**: `SYNC_FIX` in `features/rules/models/errors.py`, `CAP-GOV-evaluation-lifecycle`,
  `CAP-DIST-in-repo-bundles`.

## Evidence

```text
errors.py: SYNC_FIX = "Run `uv run devkit sync` and commit the receipt"
reconcile-check-01 finding 2 (P3) in this unit.
```

## Disposition

- **Disposition (resolved)**: session change to `packages/devkit/src/devkit_agt/features/rules/models/errors.py`:
  `SYNC_FIX` now reads "Run `uv run devkit sync`, then commit the receipt unless the project Git-ignores it",
  matching the qualified `CAP-GOV-evaluation-lifecycle` text. Verified by `just test-affected`.
