---
id: SPEC-override-list-orphaned
title: Mark orphaned overrides in override list
summary: Add an orphaned marker to devkit override list entries whose asset no installed bundle ships, and name the OVERRIDE_ORPHANED sync warning in DOMAIN-override-lifecycle, so the command the warning points to answers which overrides to move or drop.
status: planned
created: 2026-12-07
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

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

## Source feedback

- `FB-override-list-does-not-mark-orphaned-overrides` (open): addressed directly.
- `FB-override-lifecycle-domain-omits-orphaned-warning` (open): addressed directly.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Mark orphaned overrides in override list so that system capabilities are extended.

## 3. Non-Goals

1. **Scope Excluded**: <what this change will not do>

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] <scenario>
- **Given** <precondition>
- **When** <action>
- **Then** <expected result>
