---
id: SPEC-override-list-orphaned
title: Mark orphaned overrides in override list
summary: Add an orphaned marker to devkit override list entries whose asset no installed bundle ships, and name the OVERRIDE_ORPHANED sync warning in DOMAIN-override-lifecycle, so the command the warning points to answers which overrides to move or drop.
status: in-progress
created: 2026-12-07
related_capabilities: [CAP-DIST-workspace-ownership]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-override-list-orphaned] Mark orphaned overrides in override list

## 1. Problem Statement & Motivation

`SPEC-sync-orphan-override-notice` added the `OVERRIDE_ORPHANED` sync warning, whose `[FIX]` is
`uv run devkit override list`. That command shows an orphaned override with `drift_detected: false`, like an override
without drift, so it does not answer which overrides to move or drop. `DOMAIN-override-lifecycle` also does not name
the new warning, although its update trigger fires on a new override code.

Agreed intent:

- `devkit override list` marks each entry whose asset no installed bundle ships, computed by the same
  `installed_asset` lookup the warning uses; the JSON output gains an additive field and the text output shows the
  marker. Existing fields keep their meaning.
- `DOMAIN-override-lifecycle` names the `OVERRIDE_ORPHANED` warning in its removed-asset row and closing paragraph,
  and the new marker where it describes `override list`.

Assumptions:

1. `devkit override list` has no text form: it is a JSON-only command (`boundary(json_only=True)`; the distribution
   reference says every command other than `sync`, `add` and `remove` prints exactly one JSON object). The marker is
   therefore the JSON field alone; adding a text renderer is outside the agreed scope.
2. "The same lookup as the warning" includes the warning's exclusion of a bundle whose package fails to load: its
   assets are unknown, so its overrides are not marked.

## Source feedback

- `FB-override-list-does-not-mark-orphaned-overrides` (open): addressed directly.
- `FB-override-lifecycle-domain-omits-orphaned-warning` (open): addressed directly.

## 2. User Stories

- **US-1**: As an agent that received the `OVERRIDE_ORPHANED` warning, I want `devkit override list` to mark the
  orphaned overrides, so that the command the warning names tells me which overrides to re-create or remove.
- **US-2**: As a reader of `DOMAIN-override-lifecycle`, I want the removed-asset state to name its sync warning and
  list marker, so that the domain map covers every override code the capability defines.

## 3. Non-Goals

1. **Scope Excluded**: No text output for `override list`, no change to the `OVERRIDE_ORPHANED` warning, and no
   change to `override diff`, `override accept` or `override remove`; existing `override list` fields keep their
   names and values.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] An override of an asset its bundle dropped is marked

- **Given** a project whose override `a:helper` is recorded and whose bundle `a` was upgraded to a version without
  `helper`
- **When** `devkit override list` runs
- **Then** it exits `0` and the `a:helper` entry carries `"orphaned": true` beside unchanged `bundle`, `asset`,
  `kind`, `relative_path` and `"drift_detected": false`

### [AC-02] An override of an uninstalled bundle is marked

- **Given** a recorded override `gone:guide` whose bundle package is no longer installed
- **When** `devkit override list` runs
- **Then** the `gone:guide` entry carries `"orphaned": true`

### [AC-03] Overrides that apply or apply again are not marked

- **Given** a recorded override of a deployed asset, a recorded override of an asset whose bundle is deselected, and
  a recorded override under a bundle whose package fails to load
- **When** `devkit override list` runs
- **Then** each of these entries carries `"orphaned": false`, the same set the `OVERRIDE_ORPHANED` warning leaves out

### [AC-04] The Living Spec names the marker and the warning

- **Given** the delivered change
- **When** `DOMAIN-override-lifecycle`, `CAP-DIST-workspace-ownership` §3 and the distribution reference are read
- **Then** the domain's removed-asset row names the `OVERRIDE_ORPHANED` warning (`[FIX]` `uv run devkit override list`)
  and the `orphaned: true` marker, its closing paragraph names `OVERRIDE_ORPHANED` beside `ORPHAN_LEFT` as a warning
  about records, and the capability and reference list `orphaned` among the `override list` fields
