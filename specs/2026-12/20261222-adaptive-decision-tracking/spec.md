---
id: SPEC-adaptive-decision-tracking
title: Trace Adaptive choices affected by a changed assumption
summary: Use optional links to explain which retained choices need review and disclose missing coverage without reopening work.
status: in-progress
created: 2026-12-22
decomposed_from: PROP-shared-development-backlog
related_capabilities: [CAP-DLV-adaptive-development]
related_usecases: [UC-advance-an-idea]
workflow: sdd-spec-feature
---

# [SPEC-adaptive-decision-tracking] Trace Adaptive choices affected by a changed assumption

## 1. Problem Statement & Motivation

Handed off from proposal PROP-adaptive-decision-tracking on 2026-12-22.
- **Preserved Materials**: `docs/materials/2026-12/20261222-adaptive-decision-tracking`
- Target Docs Blueprint: `PROP-adaptive-decision-tracking-target` (Living Spec targets for this plan and reconcile.md)

### 1. Background & Hypothesis

`CAP-DLV-adaptive-development#useful-alternatives` and the “Product notes and resume” contract preserve useful
alternatives and reopening conditions. A later change to one assumption can affect several choices.
Optional direct links let the Host explain which recorded decisions need another look.

For example, a team defers import cancellation because imports finish within a second.
That assumption also informs the choice to omit progress reporting. If new measurements
show minute-long imports, surface both choices for review. Keep an unrelated file-format
choice intact. Reconsideration alone changes neither an accepted decision nor the backlog.

## 2. User Stories

- **US-1**. As a product owner in `UC-advance-an-idea`, I want to see which choices depended on a
  challenged assumption or earlier decision, even when a different Host resumes the work.
- **US-2**. As the Host, I want to explain what the evidence supports without changing the work.

## 3. Non-Goals

**Scope Excluded**. No workspace, new record requirement, parser, registry, command, transitive
analysis, history reconstruction or change to authority, checkpoint format or task selection.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Immediate review

- **Given** a live conversation with no workspace, two current choices explicitly depend on the
  unique local assumption “Import duration” (under a second), a third depends only on cancellation
  and a fourth selects CSV.
- **When** measurements show a minute per import,
- **Then** the Host reports exactly two direct choices with both source references and distinct
  consequences for cancellation and progress. It identifies the examined conversation and limits.

### [AC-02] Fresh review

- **Given** the same choices in retained notes, with a premise in a project decision identified
  by full ID and passage, a separate prose match and an unavailable note,
- **When** a fresh Host resumes and reviews the premise without the conversation,
- **Then** it rechecks source and applicability, reports both direct choices and reasons, separates
  the possible match, and names examined sources and the missing coverage.

### [AC-03] No confirmed links

- **Given** only a possible prose match and broken, ambiguous, stale and conflicting references,
- **When** the owner asks for impact,
- **Then** the Host reports zero confirmed choices in the examined records, names each unresolved
  reference and separates the possible match. It makes no claim of project-wide absence.

### [AC-04] Authority and compatibility

- **Given** current decisions, records, a queue and independently authorized work,
- **When** the Host performs any of these reviews,
- **Then** the review leaves those inputs unchanged and starts or reopens zero tasks. Independent
  work continues under its existing authority. The notes remain readable without the guidance.
