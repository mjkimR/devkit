---
id: SPEC-fixed-guides
title: Manage common documentation guides and preserve local notes
summary: Synchronize fixed area guides and leave local explanations and starter content under project ownership.
status: in-progress
created: 2026-12-31
related_capabilities: [CAP-DOCS-docs-bundle, CAP-DIST-workspace-ownership, CAP-DIST-sync-and-transactions]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-fixed-guides] Manage common documentation guides and preserve local notes

## 1. Problem Statement & Motivation

**Purpose.** Maintain writing guides once per installed version while project authors retain their own examples.

## 2. User Stories

- **US-1**: As an author I need upgrades to preserve local guidance.

## 3. Non-Goals

1. **Scope Excluded**: OS enforcement, remote updates and automatic migration of ambiguous prose.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Fixed guides
- **Given** core or full docs
- **When** sync runs
- **Then** install, restore and update six area READMEs. Identify the owner and optional LOCAL.md. Only full seeds the remaining files.

### [AC-02] Protection
- **Given** edited, foreign or unsafe guides
- **When** checked or synchronized
- **Then** report errors and refuse destructive writes. Preserve local notes, root README and Steering. Respect preview, locked and journal safeguards.

### [AC-03] Migration
- **Given** previous installations
- **When** upgrading
- **Then** remove the starter comparison command and digest writes. Accept prior receipts and preserve user files. Migrate local content separately.
