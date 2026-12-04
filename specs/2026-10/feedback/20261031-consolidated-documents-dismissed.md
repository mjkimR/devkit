---
id: FB-consolidated-documents-dismissed
title: Documents feedback, dismissed
summary: Living Spec document model, references, contract evidence coverage, and reference code documentation.
target: docs/capabilities/documents/
status: dismissed
created_at: 2026-10-31
aliases:
  - FB-compacted-documents-dismissed
  - FB-backfill-acceptance-omits-sync-output
  - FB-code-condition-rule-deferred
  - FB-evidence-covers-part-of-a-rule
  - FB-local-worktree-copy-premise-root-policy
---

# [FB-consolidated-documents-dismissed] Documents feedback, dismissed

## FB-backfill-acceptance-omits-sync-output

- **Symptom**: Backfill acceptance forbids non-test file changes although marking in-source bundle rule tests needs a sync receipt update
- **Response**: Dismissed as already addressed: `SPEC-contract-evidence-platform` allowed and declared `.devkit/installation.json` as sync output
- **Reason**: The other unit waived the finding once, both units are completed and no backfill is pending.

## FB-code-condition-rule-deferred

- **Symptom**: Evaluate a rule that every declared code has a documented trigger condition
- **Response**: Dismissed; raise a new feedback item when a review misses an undocumented code condition, the evidence this rule needs
- **Reason**: An open item whose only trigger is "after five specs" has no owner that rechecks it, and `reconcile-reviewer` already reports a new code without a documented condition as P2 on every change.

## FB-evidence-covers-part-of-a-rule

- **Symptom**: A contract marker counts a multi-clause rule as covered when a test verifies only one clause
- **Response**: Dismissed as normal behavior under `CAP-DOCS-contract-evidence`
- **Reason**: `covered` means a counted contract test, and `[partial]` describes partial implementation, not partial verification.

## FB-local-worktree-copy-premise-root-policy

- **Symptom**: Worktree copy acceptance should distinguish nested helper paths from project roots
- **Response**: Dismissed outcome
- **Reason**: dismissed. A one-off interpretation in a completed unit, already recorded in its plan and covered by `test_nested_project_helper_uses_corresponding_path`; the target is a dated material and no recurring asset needs a change.
