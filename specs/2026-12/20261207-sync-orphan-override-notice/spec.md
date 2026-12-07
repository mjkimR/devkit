---
id: SPEC-sync-orphan-override-notice
title: Sync notice for overrides of removed assets
summary: Make devkit sync emit a stable notice, with an action naming devkit override list, when a project override targets an asset that no selected bundle ships any longer, so a bundle move or removal does not leave overrides silently inert.
status: in-progress
created: 2026-12-07
related_capabilities: [CAP-DIST-workspace-ownership, CAP-DIST-sync-and-transactions]
related_usecases: []
workflow: sdd-spec-feature
---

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

`CAP-DIST-workspace-ownership` §3 already keeps such an override's receipt record while files remain under its own
override path, and `devkit override list` reports it with no current upstream digest. This spec makes every sync
report those records in one warning.

## Source feedback

- `FB-sync-silent-on-override-of-removed-asset` (open): this spec addresses it directly.

## 2. User Stories

- **US-1**: As an agent running `devkit sync` after a package upgrade, I want a warning when an override the project
  holds no longer applies, so that I move or drop it instead of assuming the customization is still deployed.
- **US-2**: As a CI gate running `devkit sync --check --strict`, I want the same warning to fail the check, so that an
  inert override cannot stay unnoticed in a synchronized checkout.

## 3. Non-Goals

1. **Scope Excluded**: override files no sync has ever recorded (written by hand under a bundle path that never
   matched an asset). Only override records in the receipt are checked, the ones `devkit override list` lists.
2. **Scope Excluded**: overrides of an asset its installed bundle still ships but this sync does not deploy (bundle
   deselected, preset narrowed). They apply again once the asset is selected again (`OVERRIDE_RETAINED`).
3. **Scope Excluded**: overrides under a bundle whose package is installed but cannot be loaded; its
   `BUNDLE_PACKAGE_INVALID` warning already names it.
4. **Scope Excluded**: role entries in `.devkit/config.toml`; an unknown role already fails with `CONFIG_INVALID`.
5. **Scope Excluded**: reporting the warning from `devkit status`, and deleting or moving any override file.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Sync warns about an override of an asset its bundle no longer ships
- **Given** a project with a recorded override of `a:helper` whose file remains at
  `.devkit/overrides/a/subagents/helper.md`, and an upgraded bundle `a` without the asset `helper`
- **When** `devkit sync` runs
- **Then** it returns normally, its result's `notices` hold exactly one `OVERRIDE_ORPHANED` entry at level `WARNING`
  whose message names `a:helper`, whose `target_files` are `[".devkit/overrides/a/subagents/helper.md"]` and whose
  `fix` is `uv run devkit override list`, and the receipt still records the override of `a:helper`

### [AC-02] A bundle no longer installed counts as well
- **Given** a recorded override of `gone:guide` whose file remains, and no installed bundle named `gone`
- **When** `devkit sync` runs
- **Then** its `OVERRIDE_ORPHANED` notice names `gone:guide` and targets `.devkit/overrides/gone/guide.md`

### [AC-03] One notice lists every orphaned override
- **Given** two recorded overrides of removed assets in different bundles
- **When** `devkit sync` runs
- **Then** `notices` hold exactly one `OVERRIDE_ORPHANED` entry naming both selectors in sorted order, with both
  override paths as `target_files`

### [AC-04] Overrides that still apply or apply again are not reported
- **Given** a recorded override of a deployed asset, and another of an asset its installed bundle still ships while
  the bundle is deselected
- **When** `devkit sync` runs
- **Then** `notices` hold no `OVERRIDE_ORPHANED` entry

### [AC-05] Removing the orphaned override ends the warning
- **Given** the project of AC-01 after its sync
- **When** `devkit override remove a:helper` runs, then `devkit sync`
- **Then** neither the remove result's `notices` nor the sync's hold an `OVERRIDE_ORPHANED` entry

### [AC-06] Check and strict exit codes
- **Given** the project of AC-01 after its sync, with nothing left to synchronize
- **When** `devkit sync --check` runs, then `devkit sync --check --strict`, then `devkit sync --check --format json`
- **Then** the first exits `0` and prints a `[WARN]   (OVERRIDE_ORPHANED)` block on stderr with an `[ACTION] CONTINUE`
  line and `[FIX]    uv run devkit override list`; the second exits `1`; the third exits `0` with the notice under
  `notices`
