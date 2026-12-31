---
id: SPEC-default-doc-starters
title: Seed project documentation by default
summary: Install project-owned starters through docs core, preserve equivalent documents and surface unfinished starter content in documentation reviews.
status: in-progress
created: 2026-12-31
related_capabilities: [CAP-DOCS-docs-bundle, CAP-DIST-sync-and-transactions, CAP-HARN-agent-guidance, CAP-DIST-essential-bundle]
related_usecases: [UC-adopt-in-an-existing-repository]
workflow: sdd-spec-feature
---

# [SPEC-default-doc-starters] Seed project documentation by default

## 1. Problem Statement & Motivation

**Purpose.** Give new and existing repositories useful starting points through ordinary installation.
A separate choice hides starters. Renamed chapters can turn an upgrade into duplicate documentation.

## 2. User Stories

- As an owner following `UC-adopt-in-an-existing-repository`, I want missing starters without losing project text.
- As a maintainer, I want unfinished guidance identified when it matters to my selected review.

## 3. Non-Goals

**Scope Excluded**. No change to code sweep, automatic completion, baseline ledger, semantic inference or external repositories.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Default installation
- **Given** an empty project with the docs bundle
- **When** sync applies core
- **Then** it installs six managed guides and 13 project-owned starters, creates zero optional local notes and offers no separate skeleton preset.

### [AC-02] Existing projects
- **Given** existing copies or a renamed project architecture chapter recognizable by chapter number or ID
- **When** preview, check and sync plan missing starters
- **Then** zero existing copies change and zero matching chapters are created. Unrelated package chapters do not suppress root seeds. A second sync has zero seed actions. Existing layout and unsafe path refusals remain in force.

### [AC-03] Adoption
- **Given** previous explicit selections and a project with differently named documents
- **When** the owner follows migration and adoption instructions
- **Then** one core selection suffices, manual review covers unidentifiable equivalents before apply and guidance distinguishes evidence for new and existing projects.

### [AC-04] Targeted enrichment
- **Given** substantive placeholder content and intentional empty examples
- **When** the owner invokes kit-docs-enrich on a relevant focus
- **Then** the skill examines only meaningful gaps, requires evidence and authorization to fill them and introduces zero blanket warnings or changes to code sweep.
