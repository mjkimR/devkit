---
id: SPEC-purpose-grouped-docs
title: Group documents by purpose and find decisions by subject
summary: Group project and package documents by purpose, keeping kind and area within each group. Find the decisions that apply to a subject across those groups without duplicating rules.
status: in-progress
created: 2026-12-25
supersedes: PROP-decision-document-layout
related_capabilities: [CAP-DOCS-document-model, CAP-DOCS-docs-bundle, CAP-DOCS-document-lookup, CAP-DOCS-namespaces, CAP-DIST-sync-and-transactions]
related_usecases: [UC-find-the-right-documents]
workflow: sdd-spec-feature
---

# [SPEC-purpose-grouped-docs] Group documents by purpose and find decisions by subject

## 1. Problem Statement & Motivation

Filing a promise needs one destination. Finding every commitment that applies to a feature can span
several destinations. Follow the placement and scope decisions in `ADR-purpose-grouped-docs` and the
trial cases of `PROP-purpose-grouped-docs-target`. The handoff
preserved `MAT-purpose-grouped-trials`. The filing comparison there leaves the accuracy benefit unproved.

## 2. User Stories

- US-1. As a maintainer I can file a rule, background, evidence or work at one canonical location.
- US-2. As an installed project owner I can move each root manually and resume work without overwriting earlier files.
- US-3. As a contributor following `UC-find-the-right-documents` I can read the choices that apply to one
  feature, subject, area or package with their sources and limits.

## 3. Non-Goals

**Scope Excluded**. No invariant kind implementation or rule transfer, change to authority or delegation,
live legacy layout, automatic migration, migration tool or runbook, new Viewer screen, required index, rewrite of prior approvals, release handbooks or completed specs.
`PROP-feature-intent` owns Intent semantics. `PROP-decision-context` owns assignment-specific delivery.
`PROP-orchestration-intent` owns the paired feature records.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] One owner after relocation
- **Given** the handoff tip, project, package and archive fixtures and the blueprint placement table
- **When** each eligible document and its support move with their remaining suffix and live links
- **Then** every source has one destination, with zero ID, alias, scope, status or live target losses.
  Keep remarks, root README and dated workspaces in place. Reserve `direction/invariants/<area>/`.

### [AC-02] Grouped paths in every live root
- **Given** a fresh or installed project and its independent package roots
- **When** context, registers, the skeleton, rules, work creation or fixes use a root
- **Then** read and write documents only at grouped paths. Before any dependent write on a root
  with old files, alone or mixed, refuse and name the old path and manual remedy. Skeleton
  preflight reports `SYNC_CONFLICT` even on dry runs. Ignore empty directories and unrelated stores.
  Do not copy, overwrite or move project files. Owners switch repositories manually.

### [AC-03] Discovery and resume
- **Given** grouped live roots, wrong-depth anchors, completed work and pinned trees of either generation
- **When** discovery, search, evidence, Viewer, release tooling, work scope and proposal and milestone
  transitions run on live work, or a reader explicitly inspects history
- **Then** each eligible owner resolves once at its physical path, malformed anchors resolve zero times,
  and the same grouped work resumes. Old paths in live roots never become owners. Historical reconcile targets bind only a unique eligible equivalent.

### [AC-04] Passage selection
- **Given** the independent expectations in `MAT-purpose-grouped-trials` and the ownership transfer fixtures
- **When** `devkit docs choices` follows declared links from an owner, subject, area or explicit package selection
- **Then** JSON and text return each expected passage once per applicability, with zero extra rows,
  exact optional text, source lines, scope, status and basis. Keep reverse consumers separate.
  Match all 36 trials and the 245-word distinct passage ceiling for delivery.

### [AC-05] Bounded failures
- **Given** malformed options, an incomplete declaration, ambiguous target, cycle, unsupported implication,
  incompatible refinement or a missing adoption
- **When** the reader selects choices
- **Then** argument errors exit 2. Detectable gaps preserve usable rows with `DOCS_CHOICES_INCOMPLETE`,
  exit 0 or strict exit 1, naming the location, reason and remedy. Detect an omitted adoption by
  independent comparison. Empty complete results exit 0.

### [AC-06] Safe manual switch
- **Given** an old file, a competing grouped destination or an interrupted manual switch
- **When** the owner attempts an affected write and retries after removing the old file from the root
- **Then** refused writes preserve every byte and retries create no duplicate owner.
  Verify the filing guide separately from selection.
