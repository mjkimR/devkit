---
id: FB-viewer-decision-cites-removed-milestone
title: The repository viewer decision cites a removed milestone
scope: repo
kind: friction
category: broken-reference
target: docs/decisions/2026-11/20261102-repository-viewer.md
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-22
---

# [FB-viewer-decision-cites-removed-milestone] The repository viewer decision cites a removed milestone

## 1. Friction

- **Context**. A rules check over all of `docs/` during the Living Spec reflection.
- **Expectation**. The check reports only violations of the current change.
- **Actual**. `RULE-document-reference` fails on line 85, which cites the milestone MS-catalog-and-context-scaling. Commit
  fa4f73a2f removed that milestone.
- **Workaround**. Checked the base for the same error and limited the check to the changed documents.
- **Suggestion**. Replace the citation with the live owner of that non-goal, or state the reason without a reference. The
  commit gate checks changed files only, so the error stays unnoticed until someone edits the decision.

## Evidence

`uv run devkit rules check docs/decisions/2026-11/20261102-repository-viewer.md` reports one error on `main` at dc7e2d844.

## Disposition

Resolved by `SPEC-apply-code-sweep-findings`. The decision cites `ARCH-05-1-containers`, which describes
`devkit-catalog` as opt-in bundle assets, and `uv run devkit rules check` over the whole repository reports no error.
