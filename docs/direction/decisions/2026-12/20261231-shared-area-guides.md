---
id: ADR-shared-area-guides
title: Maintain shared area guides with the installed docs bundle
summary: "For repositories with different upgrade histories, we sync six fixed guides with the docs bundle, to keep writing instructions current without a project ledger, accepting a one-time review of existing local text."
status: accepted
created_at: 2026-12-31
supersedes: [ADR-document-system]
---

# [ADR-shared-area-guides] Maintain shared area guides with the installed docs bundle

Superseded in part by `ADR-default-doc-starters`: the two-preset selection and opt-in condition for project-owned starters.

## 1. Context & Problem Statement

A write-once guide ages independently of its installed rules. An edited copy without its
original cannot tell an installer which paragraphs the project needs to keep.

## 2. Decision Drivers

- Keep instructions aligned with the installed version in every checkout.
- Preserve local text during adoption and later updates.
- Minimize recurring comparisons and manual inventories.

## 3. Considered Options

- **Keep write-once guides**. Existing prose stays in place but updates require manual comparisons.
- **Track starter hashes**. A ledger helps identify edits but requires a baseline and repeated merges.
- **Separate shared guides from local notes** (selected). A bounded set of files can follow package
  upgrades after one review of existing content.

## 4. Decision Outcome

- Both presets manage the same six area READMEs. → `CAP-DOCS-docs-bundle#shared-area-guides`
- Projects retain optional local explanations. → `CAP-DOCS-docs-bundle#project-notes`
- Separating the two removes the recurring merge cost and keeps local examples available offline.

Supersedes in part `ADR-document-system`: the skeleton preset asset list and the guarantee that installation leaves every existing docs tree untouched. Project-owned starter documents remain opt-in.

## 5. Consequences

An existing project may need to move local explanations before its first sync.
Changes to the shared guides travel with the installed bundle. Review any expansion of the
six paths for collisions with project-owned files.

## 6. Confirmation

`RULE-docs-entrypoint` compares installed and visible copies. Distribution tests cover receipt loss,
conflicting text, recovery and local note preservation.
