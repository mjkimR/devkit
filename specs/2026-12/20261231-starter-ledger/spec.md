---
id: SPEC-starter-ledger
title: Preserve starter origins across checkouts
summary: Carry known starter hashes through projects with local installation receipts.
status: in-progress
created: 2026-12-31
related_capabilities: [CAP-DOCS-docs-bundle, CAP-DIST-workspace-ownership, CAP-DIST-sync-and-transactions]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-starter-ledger] Preserve starter origins across checkouts

## 1. Problem Statement & Motivation

**Purpose.** Keep original documentation hashes available to maintainers even when a fresh clone omits the local installation receipt.

## 2. User Stories

- **US-1**: As a game maintainer I need to compare translated guides with new defaults after cloning.

## 3. Non-Goals

1. **Scope Excluded**: Guessing historical origins, rewriting project guides, changing pins or broad text heuristics.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Portable origins
- **Given** core repair or the full docs starter
- **When** a file is created
- **Then** the same project ledger records its exact seed digest. A fresh checkout without a receipt retains comparison results.

### [AC-02] Safety
- **Given** earlier receipts, existing project files or unsafe ledger paths
- **When** sync plans changes
- **Then** carry known hashes forward without assuming existing bytes are original. Preserve edits, handle conflicts safely, and keep locked and preview modes free of ledger writes.
