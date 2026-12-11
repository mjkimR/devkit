---
id: SPEC-staged-rules-ignored-receipt
title: Staged rules gate keeps an ignored installation receipt
summary: The staged rules evaluation resolves installed bundles and rules from the working-tree receipt when .devkit/installation.json is not tracked, so config entries for selected bundles' rules no longer fail as unknown.
status: in-progress
created: 2026-12-11
related_capabilities: [CAP-GOV-evaluation-lifecycle, CAP-GATE-commit-gates, CAP-DIST-in-repo-bundles]
related_usecases: []
workflow: sdd-spec-bugfix
---

# [SPEC-staged-rules-ignored-receipt] Staged rules gate keeps an ignored installation receipt

## 1. Problem Statement & Motivation

A consumer project may keep `.devkit/installation.json` Git-ignored; game repositories do so by design. In such a
project every commit made while unstaged changes exist fails the `rules-check` commit gate (and
`devkit rules check --staged`) with `unknown rule` policy errors for the rules of selected bundles (for example the
`docs` bundle) that `.devkit/config.toml` configures. The commit passes only when the index matches the working tree,
so ordinary partial commits are blocked.

## 2. Defect Characterization

- **Current behavior**: when the staged snapshot is not evaluated in place (partial staging, an unstaged edit of a
  tracked file, a skip-worktree or assume-unchanged entry, an untracked file under `.devkit/`, `--rules-dir`) or for
  any `--ci` snapshot, `run_project_rules` materializes the Git tree into a temporary workspace. An ignored receipt is
  never part of a Git tree, so the materialized workspace has no receipt: `resolve_managed_rules` loads no
  synchronized rule, and `validate_policy` reports each `[rules]` phase override, severity override or settings
  entry naming a bundle rule as an unknown rule (`RULES_POLICY_INVALID`), which fails the run (`RULES_RUN_FAILED`
  in the gate).
- **Expected behavior and its basis**: the snapshot run evaluates the rules the project has installed
  (`CAP-GOV-evaluation-lifecycle` §6: the receipt and synchronized rules define the rule set; `CAP-GATE-commit-gates`
  `rules-check` evaluates the project's rules on what is committed). When the receipt is absent from the snapshot and
  Git-ignored in the working tree, no tree can carry it, so the working tree's receipt is the installation record:
  the materialized workspace uses it, and managed rule copies keep their hash check against it. Supplied by the task
  instruction.
- **Behavior to preserve**:
  - A tracked receipt is read from the snapshot: an unstaged receipt edit cannot change a staged result
    (`CAP-GOV-evaluation-lifecycle` §6, "policy must be staged to take effect in a gate").
  - An untracked, non-ignored receipt is not used by a materialized snapshot: it still forces materialization and
    must be staged to take effect.
  - `.devkit/config.toml`, tracked overrides and `--rules-dir` still come from the snapshot; managed copies are still
    read from the working tree only when they match the receipt's hash.
  - The in-place staged path is unchanged.
  - Existing tests: `packages/devkit/tests/integration/features/rules/engine/test_project.py`,
    `test_discovery.py` beside it, `packages/devkit/tests/integration/features/rules/workspace/test_snapshot.py` and
    the gate tests under `packages/devkit/tests/*/features/gate/`.
- **Reproduction conditions**: a Git repository whose `.gitignore` ignores `.devkit/installation.json` and
  `.devkit/managed/`; a synchronized rule under `.devkit/managed/` recorded in the receipt; a tracked
  `.devkit/config.toml` with a `[rules]` entry for that rule; a staged change plus an unstaged edit of a tracked
  file; then `run_project_rules(root, snapshot=git_snapshot(root, staged=True))` (the `rules-check` gate's call).

## 3. Non-Goals

1. **Scope Excluded**: no change to the in-place condition, to how a tracked receipt is read, to untracked
   non-ignored `.devkit/` files or to the receipt's schema, location or the recommendation to track it.
2. **Scope Excluded**: no fallback for `.devkit/config.toml`, overrides or other ignored files; only the receipt.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] An ignored receipt supplies a materialized snapshot's rules
- **Given** a repository that Git-ignores `.devkit/installation.json` and `.devkit/managed/`, a synchronized rule
  recorded in the working-tree receipt, and a tracked `.devkit/config.toml` configuring that rule
- **When** a staged snapshot with an unstaged edit (so it is materialized), or a `--ci` snapshot, is evaluated
- **Then** the rule loads from the working-tree receipt, the run has no load or policy error, and the rule runs on
  the snapshot's changed files

### [AC-02] A tracked receipt keeps staged behavior
- **Given** a tracked receipt whose staged version differs from an unstaged working-tree version
- **When** the staged snapshot is materialized and evaluated
- **Then** the staged receipt decides the loaded rules, as before

### [AC-03] An untracked, non-ignored receipt is not borrowed
- **Given** a receipt that is neither tracked nor ignored
- **When** a staged snapshot is materialized and evaluated
- **Then** the working-tree receipt is not used, as before; staging it makes it take effect
