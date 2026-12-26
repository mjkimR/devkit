---
id: SPEC-decision-reading-guide
title: Clarify how to find and apply governing decisions
summary: Align upgrade instructions, decision lookup examples and agent guidance with current document paths and mode-specific authority.
status: in-progress
created: 2026-12-26
related_capabilities: [CAP-DOCS-document-model, CAP-DOCS-document-lookup, CAP-HARN-agent-guidance]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-decision-reading-guide] Clarify how to find and apply governing decisions

## 1. Problem Statement & Motivation

**Purpose.** Help users and agents upgrading devkit find the original decision and apply only current,
authorized package limits. The old Steering directory held background. A path match or a broad query
can suggest a choice without establishing its authority for this consumer.

## 2. User Stories

- **US-1** As a maintainer I can move documents safely and distinguish background from project direction.
- **US-2** As an agent I can trace a decision through the right owner and mode and check delivery evidence.

## 3. Non-Goals

**Scope Excluded**. No automatic migration, decision or milestone changes, comparisons of approaches,
new gates, interfaces or changes to selection. The companion index repair has its own implementation.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Preserve grouped documents

- **Given** a project with old project, package or archived files under `ADR-purpose-grouped-docs` §4
- **When** a maintainer follows the upgrade guide
- **Then** all 14 previous prefixes have destinations, nested roadmap archives move to the root archive,
  occupied paths stop a move and post-checks test identity and links. Manual migration preserves history.

### [AC-02] Read project direction in full

- **Given** `ADR-project-steering-reading` §4 and `CAP-DOCS-document-model#steering-documents`
- **When** a designer frames options or a writer needs a register
- **Then** the documentation distinguishes all active direct project topics read in full from background
  selected by summary. The rule keeps its ID and checks only background and the legacy glossary location.
  Routine execution gains no design read.

### [AC-03] Verify the adoption

- **Given** `ADR-human-decision-authority` §4 and `CAP-DOCS-document-lookup` §3.11
- **When** an agent sees a local refinement and only a planned intermediary adopts its project parent
- **Then** guidance calls for the feature owner and concrete mode plus the original current route and
  grant. The mode-specific query keeps the parent and reports the gap. Legacy output stays compatible.
  Paths and purposes grant no authority. Adaptive lookup stays advisory.

### [AC-04] Trace a real choice

- **Given** `ADR-adaptive-host-discretion` §4 and `ADR-active-orchestrate-delegation` §4
- **When** a reader follows the delegation examples
- **Then** both modes return passages, with the Host free to do a small Adaptive fix and explicit
  orchestration delegating a fix and its test despite the extra cost where its limits permit.
  Explain where rules live without inventing an invariant. Skill inventories follow the shipped lookups.

### [AC-05] Interpret evidence

- **Given** `INV-request-ownership#origin-is-history` and the Host's companion scan wording assignment
- **When** a reader checks a former milestone or an incomplete index
- **Then** the roadmap separates proposal membership, pickup history and verified outcomes.
  The warning row preserves strict and conflict behavior and identifies scan failures by affected path.
