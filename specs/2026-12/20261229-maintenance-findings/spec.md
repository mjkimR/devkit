---
id: SPEC-maintenance-findings
title: Apply the eleven maintenance sweep decisions
summary: Align shared symbol selection, reuse declaration analysis within a batch, consolidate Adaptive Git queries, and strengthen tests and guidance.
status: in-progress
created: 2026-12-29
related_capabilities: [CAP-HARN-shared-code, CAP-DOCS-document-lookup, CAP-DLV-adaptive-kernel]
related_usecases: [UC-find-the-right-documents]
workflow: sdd-spec-feature
---

# [SPEC-maintenance-findings] Apply the eleven maintenance sweep decisions

## 1. Problem Statement & Motivation

**Purpose.** Make the maintenance sweep decisions reliable for agents choosing shared code, consulting project
decisions and verifying work. Direct file discovery diverges from directory discovery. Batch lookups repeat
analysis. Five tests can pass with missing results and three instructions misstate observable behavior.
The owner approved findings 1–11 of `MAT-maintenance-code-sweep` together.

## 2. User Stories

- **US-1** As an agent, I need consistent source selection and independent results in `UC-find-the-right-documents`.
- **US-2** As a maintainer, I need tests that detect omissions, one Git interpretation and accurate instructions.

## 3. Non-Goals

- **Scope Excluded** No new interface, persistent cache, branch policy, workflow, external rollout or CI dispatch.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Shared source eligibility and aliases

- **Given** an agent names the same file directly or through its parent under `CAP-HARN-shared-code#visibility`,
- **When** the map and placement rule inspect the eligible set,
- **Then** ignored and pinned copies and excluded dependency paths contribute zero symbols, an ordinary linked source counts once and a distinct duplicate reports exactly two locations.

### [AC-02] Batch equivalence and complete unresolved references

- **Given** multiple selections against one snapshot under `CAP-DOCS-document-lookup`,
- **When** the caller mixes owners, paths, modes, partial failures and typed links,
- **Then** each eligible declaration is scanned once and the original bytes, order, positions, notices and exit codes remain stable. Both unresolved references remain visible in the typed-link fixture.

### [AC-03] Tests reject missing outputs

- **Given** the three fixtures in findings 4, 5 and 11,
- **When** a maintainer checks mixed-case completion, a malformed unrelated spec or alias repair,
- **Then** require two historical documents, one real fresh proposal and two unfixable diagnostics respectively.

### [AC-04] Optional and required Git resolution

- **Given** the context, boundary and plan consumers of `CAP-DLV-adaptive-kernel`,
- **When** HEAD or a supplied revision cannot resolve,
- **Then** context still gets no commit, required consumers still raise `ADAPTIVE_REVISION_UNRESOLVED`, and only ancestor exit 1 means false. Preserve Git errors and full ID checks.

### [AC-05] Accurate guidance

- **Given** an agent reads the lookup guarantee, gate instructions or file budget guide,
- **When** the agent works in a linked checkout or a workspace with a configured budget or memo,
- **Then** identify the common Git directory, path inheritance, conditional memo writes and the read-only exceptions. Keep existing settings and output.
