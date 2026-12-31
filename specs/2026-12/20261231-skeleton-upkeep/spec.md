---
id: SPEC-skeleton-upkeep
title: Restore missing documentation and compare installed seeds safely
summary: Detect missing entry points and changed upstream defaults offline while preserving project-owned files.
status: in-progress
created: 2026-12-31
related_capabilities: [CAP-DOCS-docs-bundle, CAP-DIST-workspace-ownership, CAP-DIST-sync-and-transactions]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-skeleton-upkeep] Restore missing documentation and compare installed seeds safely

## 1. Problem Statement & Motivation

**Purpose.** Help maintainers restore missing documentation entry points and review upstream template changes without losing the project's own guides. A localized README can have a different reading order and examples from the installed seed.

## 2. User Stories

- **US-1**: As a maintainer I want offline checks and an explicit missing-only repair.
- **US-2**: As a document owner I want evidence of an upstream change and a local diff before merging it.

## 3. Non-Goals

1. **Scope Excluded**: Automatic replacement, remote downloads, legacy path migration, history cleanup and generation of project goals.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Missing entry points
- **Given** a core project with a populated document area or a project selecting the skeleton
- **When** a maintainer runs the document rules
- **Then** missing seeded READMEs in used areas (all seeded files for a skeleton) produce warnings without writes. Empty core areas and Steering produce none.

### [AC-02] Explicit restoration
- **Given** a missing eligible file and a customized neighbor
- **When** the maintainer follows the explicit repair instruction twice
- **Then** the first repair uses the installed offline seed and the second writes zero files. Existing bytes and symlink targets remain unchanged.

### [AC-03] Original baseline
- **Given** sync creates a new seed
- **When** a later sync sees different upstream content
- **Then** the original SHA-256 remains in the receipt. Existing unrecorded files acquire no invented origin. Locked sync preserves the established presence-only contract.

### [AC-04] Compare without replacement
- **Given** unchanged originals, local edits, new upstream files and older receipts without a baseline
- **When** the maintainer requests a skeleton comparison
- **Then** the report distinguishes updates from customized files, missing or new files and unknown provenance, offers an opt-in diff and manual merge guidance, and changes zero existing files.
