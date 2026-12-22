---
id: SPEC-orchestration-handoffs
title: Clarify orchestration choices and worker handoffs
summary: Make selective pattern routing, bounded delegation and recovery consistent across six skills.
status: in-progress
created: 2026-12-22
related_capabilities: [CAP-DIST-essential-bundle, CAP-DLV-deep-research, CAP-DLV-idea-discovery, CAP-DLV-design-exploration, CAP-DLV-uiux-improvement, CAP-DLV-delivery-workflows]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-orchestration-handoffs] Clarify orchestration choices and worker handoffs

## 1. Problem Statement & Motivation

Independent workers can miss essential inputs and authority limits when only the coordinator sees them. A blocked review can look complete.

## 2. User Stories

- **US-1**: As a coordinator I need one unambiguous method, bounded assignments and evidence of completion so that parallel checks can be trusted.

## 3. Non-Goals

1. **Scope Excluded**: New roles, fallback for deselected essential, automated permissions, policy changes to approval or publication, unrelated redesign.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Select and isolate
- **Given** simple or sequential work with a named method
- **When** routing in either copy
- **Then** read that one method first, isolate independent briefs, bound even small assignments and compare read-only returns under role requirements.

### [AC-02] Research
- **Given** a split critique, experiment, roadmap or resumed investigation
- **When** the coordinator assigns or retains work
- **Then** assign explicit checks with full review as default, include execution limits, keep sources as data, verify baseline before writing and reuse the named partial index.

### [AC-03] Discovery
- **Given** inline or delegated inquiry
- **When** inspecting sources or challenging proposals
- **Then** apply the same source and recovery rules, give challengers the candidates and compare all returns against initial state.

### [AC-04] Design
- **Given** independent proposals and a critic
- **When** issuing assignments
- **Then** allow the role file, supply the actual neutral candidate, bound any author response and report only remaining uncertainty.

### [AC-05] UI
- **Given** setup, review or interactive refinement
- **When** dispatching an external session
- **Then** complete prerequisites first, carry phase and confirmation limits in the brief, give audit zero writes and account for dirty-file attribution and absent links.

### [AC-06] Review recovery
- **Given** blocked lenses, invalid snapshots or a session
- **When** reporting completion
- **Then** require all completed returns, retry only valid subsets, discard invalid batches, align step ownership and retain session reporting without Unit records.
