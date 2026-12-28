---
id: FB-consolidated-documents-dismissed
title: Documents feedback, dismissed
summary: Document identity, historical citations, ownership conflicts, supersession, contract evidence and reference documentation.
target: docs/behavior/capabilities/documents/
status: dismissed
created_at: 2026-10-31
aliases:
  - FB-compacted-documents-dismissed
  - FB-backfill-acceptance-omits-sync-output
  - FB-code-condition-rule-deferred
  - FB-evidence-covers-part-of-a-rule
  - FB-local-worktree-copy-premise-root-policy
  - FB-capability-rename-blocked-by-open-feedback
  - FB-padr-whole-supersession-needs-partial-statement
  - FB-reader-misses-history-of-a-conflict
  - FB-historical-rule-citations-unchecked
  - FB-id-convention-duplicate-numeric-message
  - FB-planned-rule-cli-citation-guidance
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

## FB-capability-rename-blocked-by-open-feedback

- **Symptom**: Renaming a capability ID fails rules because open feedback records outside the unit cite the old ID
- **Response**: Dismissed. Keep the rename scope and `devkit rules fix` procedure.
- **Reason**: The template already includes affected feedback. Reconsider if a rename still fails with those records in scope.

## FB-padr-whole-supersession-needs-partial-statement

- **Symptom**: A PADR that wholly supersedes an ADR must still write a partial-supersession statement
- **Response**: Dismissed. Keep the whole-replacement statement in the PADR until Development marks the target superseded.
- **Reason**: The exemption applies only to an already superseded target. Revisit if naming every decision cannot express a replacement.

## FB-reader-misses-history-of-a-conflict

- **Symptom**: The document reader sees only present files when it judges conflicting ownership
- **Response**: Dismissed. Keep the Host's history and reciprocal-link checks under `INV-request-ownership#conflicting-evidence` and `shared-backlog`.
- **Reason**: Automatic traversal would need a concrete conflict that escapes those checks.

## FB-historical-rule-citations-unchecked

- **Symptom**: A rule citation in a historical document is never checked, so deleting a rule leaves a silent dangling citation
- **Response**: Dismissed. Retain the history exclusion in `ADR-capability-rule-ids`.
- **Reason**: No dangling citation was found. Revisit through a new ADR if a missing historical rule causes a misreading.

## FB-id-convention-duplicate-numeric-message

- **Symptom**: RULE-id-convention may report the number-based identifier message twice for one file
- **Response**: Dismissed. Keep one diagnostic per occurrence line.
- **Reason**: The fixture repeats the ID in its frontmatter and heading.

## FB-planned-rule-cli-citation-guidance

- **Symptom**: Planned-rule guidance does not say how to cite a CLI option that does not exist yet
- **Response**: Dismissed. Keep planned CLI options in prose and draft rules in `target-docs.md`.
- **Reason**: The CLI contract check excludes these proposal drafts. Reconsider if a doc-first planned rule fails on a future option.
