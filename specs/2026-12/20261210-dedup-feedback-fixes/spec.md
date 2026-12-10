---
id: SPEC-dedup-feedback-fixes
title: Resolve the bundle-guidance-dedup feedback
summary: Warn when sync drops an override because its asset changed kind, point the summary and steering rules' related guidance at their own guides, and correct the root README's description of guides/.
status: in-progress
created: 2026-12-10
related_capabilities: [CAP-DIST-workspace-ownership, CAP-GOV-spec-rules]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-dedup-feedback-fixes] Resolve the bundle-guidance-dedup feedback

## 1. Problem Statement & Motivation

`SPEC-bundle-guidance-dedup` left three open feedback records.

1. When a bundle keeps an asset ID but changes its kind (and with it the asset's source path, as
   `devkit:content-snapshot` moved from `instructions/` to `playbooks/`), `devkit sync` drops the project's override
   record of that asset, deploys the upstream body and leaves the old override file in place. No notice says the
   project's adaptation stopped applying. The `OVERRIDE_ORPHANED` warning of `CAP-DIST-workspace-ownership` §3 covers
   only assets no installed bundle ships.
2. `RULE-document-summary` and `RULE-steering-documents` name `docs:living-spec-writing` as related guidance, so
   `devkit rules explain` sends the reader to a one-line pointer back to the same explain output: the rule guides now
   own the mechanics.
3. The root README describes `guides/` as the agent-facing installation guides only, while `guides/bundles/` now holds
   a human bundle usage guide.

## Source feedback

- `FB-sync-silent-on-override-of-rekinded-asset` (open): addressed by AC-01 to AC-04.
- `FB-summary-steering-rules-related-points-back` (open): addressed by AC-05.
- `FB-readme-guides-description-omits-human-guides` (open): addressed by AC-06.

## 2. User Stories

- **US-1**: As an agent running `devkit sync` after a bundle upgrade, I want a warning when an override stops applying
  because its asset moved to another kind or path, so that I re-create it instead of assuming the adaptation is
  still deployed.
- **US-2**: As an agent reading `devkit rules explain` for the summary or steering rule, I want RELATED to name only
  guidance that adds to the rule guide, so that I do not follow a pointer back to the same output.
- **US-3**: As a reader of the root README, I want the repository map to describe every kind of guide under
  `guides/`, so that I do not take a human guide for agent installation guidance.

## 3. Non-Goals

1. **Scope Excluded**: migrating an override to the asset's new kind or path automatically; the project decides and
   re-creates it with `devkit override create`.
2. **Scope Excluded**: a new advisory code; the existing `OVERRIDE_ORPHANED` warning, its level and its exit-code
   behavior stay as `CAP-DIST-workspace-ownership` §3 defines them.
3. **Scope Excluded**: the `related` metadata of other rules, including `RULE-document-reference`, whose
   `living-spec-writing` section keeps the rename steps.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Sync warns about an override whose asset changed kind and path
- **Given** a project with a recorded override of `a:snap`, an instruction at `instructions/snap.md`, whose file
  remains at `.devkit/overrides/a/instructions/snap.md`, and an upgraded bundle `a` whose asset `snap` is a playbook
  at `playbooks/snap.md`
- **When** `devkit sync` runs
- **Then** it returns normally, its `notices` hold exactly one `OVERRIDE_ORPHANED` entry at level `WARNING` whose
  message names `a:snap` and states `instruction instructions/snap.md is now playbook playbooks/snap.md`, whose
  `target_files` are `[".devkit/overrides/a/instructions/snap.md"]`, whose `fix` is `uv run devkit override list` and
  whose `details` are `["uv run devkit override remove a:snap"]`, and the receipt still records the override of
  `a:snap` with kind `instruction`

### [AC-02] Override list marks the moved override orphaned
- **Given** the project of AC-01 after its sync
- **When** `devkit override list` runs
- **Then** the `a:snap` entry has `kind: instruction`, `relative_path: instructions/snap.md`,
  `drift_detected: false` and `orphaned: true`

### [AC-03] Removing the moved override ends the warning
- **Given** the project of AC-01 after its sync
- **When** `devkit override remove a:snap` runs, then `devkit sync`
- **Then** the remove deletes `.devkit/overrides/a/instructions/snap.md`, neither result's `notices` hold an
  `OVERRIDE_ORPHANED` entry, and the receipt holds no override of `a:snap`

### [AC-04] Overrides at the asset's current path are not orphaned
- **Given** a recorded override of a deployed asset, and another of an asset its installed bundle still ships at the
  recorded path while the bundle is deselected
- **When** `devkit sync` runs
- **Then** `notices` hold no `OVERRIDE_ORPHANED` entry

### [AC-05] Summary and steering rules name no related instruction
- **Given** the installed `docs` bundle
- **When** `devkit rules explain RULE-document-summary` and `devkit rules explain RULE-steering-documents` run
- **Then** neither output has a `[RELATED: ...]` line, both rules declare `related == ()`, and `CAP-GOV-spec-rules`
  no longer lists summary and steering among the rules whose judgment lives in `docs:living-spec-writing`

### [AC-06] README describes both kinds of guides
- **Given** the root `README.md` repository map
- **When** it is read
- **Then** its `guides/` entry names the agent-facing installation guides and the human bundle usage guides under
  `guides/bundles/`

### [AC-07] The source feedback is resolved
- **Given** the three source feedback records
- **When** this unit completes
- **Then** each has `status: resolved` and a Disposition naming `SPEC-dedup-feedback-fixes` and its verification
