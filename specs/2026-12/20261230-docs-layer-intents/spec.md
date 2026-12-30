---
id: SPEC-docs-layer-intents
title: Document layer purposes and reuse verified internal findings
summary: Record five document groups and seventeen child purposes and extend Knowledge guidance to internal and external evidence.
status: in-progress
created: 2026-12-30
related_capabilities: [CAP-DOCS-documentation-ownership, CAP-DOCS-document-model, CAP-DOCS-docs-bundle, CAP-HARN-agent-guidance]
related_usecases: [UC-find-the-right-documents]
workflow: sdd-spec-feature
---

# [SPEC-docs-layer-intents] Document layer purposes and reuse verified internal findings

## 1. Problem Statement & Motivation

**Purpose.** Help authors preserve the owner's priorities when placing information and let agents reuse verified lessons from project work alongside published findings. External-only guidance hides useful internal evidence.

## 2. User Stories

- **US-1** As an author I want to trace each document purpose to the reason for its group.
- **US-2** As a reader following `UC-find-the-right-documents` I want to check a local result as readily as a published one.

## 3. Non-Goals

1. **Scope Excluded** New storage, migrations, search behavior, automatic promotion, additional research authority and changes to project decision ownership.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Follow the approved two levels
- **Given** the owner's approved document hierarchy
- **When** a reader queries Intent choices
- **Then** five group records advance global/intent/documents-in-development and 17 child records each advance one corresponding group. Materials defers value judgments at collection.

### [AC-02] Reuse verified findings from either origin
- **Given** an internal experiment or an external publication
- **When** an author or reader follows the installed docs and development instructions
- **Then** both sources qualify under the same evidence and applicability checks. Missing evidence stays a gap and no finding authorizes adoption or external disclosure.

An ADR records the extension of the current Knowledge requirements before implementation.
