---
id: FB-backfill-acceptance-omits-sync-output
title: Backfill acceptance forbids non-test file changes although marking in-source bundle rule tests needs a sync receipt update
scope: repo
kind: change-request
category: spec-ambiguity
target: PROP-contract-evidence-platform
origin: agent
severity: workaround
recurring: false
status: dismissed
created_at: 2026-12-03
---

# [FB-backfill-acceptance-omits-sync-output] Backfill acceptance forbids non-test file changes although marking in-source bundle rule tests needs a sync receipt update

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: The accepted backfill acceptance (shared wording in `SPEC-contract-evidence-spec`) says no
  test body, assertion, fixture or non-test file changes. In-source bundle rule tests are bundle sources, so adding a
  marker to them requires `devkit sync`, which rewrites the tracked receipt `.devkit/installation.json`.
- **Proposed Procedure**: In `SPEC-contract-evidence-platform`, whose owned paths also hold in-source rule tests,
  state in the acceptance that the `devkit sync` output of edited in-source rule tests is allowed and declared as
  `(sync output)` on the owning task.
- **Expected Benefit**: The review finds no literal AC violation, and no one-off exception or waiver is needed.
- **Cost & Risk**: None; the wording matches what the worker contract already requires.
- **Attempted**: In this unit the reviewer raised it as a P3 finding, waived as a one-off exception in `reverify-01`.

## Diagnostic Details

- **Reproduction**: Add a `contract` marker to an in-source rule test under a bundle's `rules/<rule>/tests/`, then
  run `uv run devkit sync`.
- **Expected / Actual**: Expected only test files to change; actual: `.devkit/installation.json` changes 4 receipt
  hash lines.
- **Versions**: base `0073a5806`.
- **Conditions**: An in-source bundle rule test directory inside the owned paths.
- **Workarounds Attempted**: Declared the receipt as `(sync output)` on Task 1.1 and waived the P3 finding.
- **Related Assets**: `SPEC-contract-evidence-spec` AC-02, `SPEC-contract-evidence-platform`, `devkit sync`.

## Evidence

```text
git diff --stat 0073a5806 -- .devkit/installation.json
 .devkit/installation.json | 8 ++++----
review-01.yaml finding 1 (P3): AC-02 literally fails on the declared sync output
```

## Resolution

- **Disposition**: Dismissal: already addressed; SPEC-contract-evidence-platform allowed and declared `.devkit/installation.json` as sync output, the other unit waived the finding once, both units are completed and no backfill is pending.
