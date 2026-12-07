---
id: SPEC-sync-orphan-override-notice
title: Sync notice for overrides of removed assets
summary: Make devkit sync emit a stable notice, with an action naming devkit override list, when a project override targets an asset that no selected bundle ships any longer, so a bundle move or removal does not leave overrides silently inert.
status: planned
created: 2026-12-07
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-sync-orphan-override-notice] Sync notice for overrides of removed assets

## 1. Problem Statement & Motivation

`SPEC-generic-subagents` moved subagents between bundles and turned several into role files. A project that held an
override of a removed asset (for example `.devkit/overrides/spec/subagents/challenger.md`) keeps it after
`devkit sync`, which succeeds silently; only `devkit override list` names the orphaned override. The override no longer
applies, and nothing tells the agent.

Agreed intent: when `devkit sync` (and `devkit sync --check`) finds a project override whose path matches no asset of a
selected bundle, it reports a stable-code notice under `notices` whose `[ACTION]` names `devkit override list`; exit
codes change only under `--strict`. Overrides of a deselected bundle and model-level role entries are in scope only
as Planning of this spec decides; config role overrides already fail with `ConfigError`.

## Source feedback

- `FB-sync-silent-on-override-of-removed-asset` (open): this spec addresses it directly.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Sync notice for overrides of removed assets so that system capabilities are extended.

## 3. Non-Goals

1. **Scope Excluded**: <what this change will not do>

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] <scenario>
- **Given** <precondition>
- **When** <action>
- **Then** <expected result>
