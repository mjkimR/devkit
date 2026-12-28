---
id: SPEC-adr-material-locations
title: File decisions under direction and materials under reference
summary: Use direction/decisions for ADRs and reference/materials for research across devkit, keeping two directory levels, document identity and proposal-local files.
status: completed
created: 2026-12-28
related_capabilities: [CAP-DOCS-document-model, CAP-DLV-proposal-handoff, CAP-VIEW-repository-viewer]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-adr-material-locations] File decisions under direction and materials under reference

## 1. Problem Statement & Motivation

**Purpose.** Help contributors find independent research even when no decision cites it.
Keep adopted rationale with project direction. Moving research alone leaves a group with only one kind.

## 2. User Stories

- **US-1** As an author I can file or locate a dated decision and an independent study by purpose.
- **US-2** As a maintainer I can read existing evidence and hand off proposals without losing files.

## 3. Non-Goals

1. **Scope Excluded** External installations, redirects for live authors, new document kinds and changes to authority.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] File by purpose
- **Given** a project or package docs root under `CAP-DOCS-document-model#purpose-groups`
- **When** an agent seeds, indexes or checks a document
- **Then** it MUST use `direction/decisions/` for ADRs and `reference/materials/` for research, keeping IDs and suffixes.

### [AC-02] Preserve evidence
- **Given** local proposal files and retained work under `CAP-DLV-proposal-handoff#padr-promotion`
- **When** a maintainer hands off a proposal or opens historical evidence
- **Then** promotion MUST use the new locations and retain dated material links, leaving local draft paths unchanged.
