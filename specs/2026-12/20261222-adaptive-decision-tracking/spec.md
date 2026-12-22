---
id: SPEC-adaptive-decision-tracking
title: Trace Adaptive choices affected by a changed assumption
summary: Use optional links to explain which retained choices need review and disclose missing coverage without reopening work.
status: planned
created: 2026-12-22
decomposed_from: PROP-shared-development-backlog
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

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

- **US-1**: As a developer/agent, I want to implement Trace Adaptive choices affected by a changed assumption so that system capabilities are extended.

## 3. Non-Goals

1. **Scope Excluded**: <what this change will not do>

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] <scenario>
- **Given** <precondition>
- **When** <action>
- **Then** <expected result>

## 5. Carried Proposal Notes

Sections of the proposal that did not map to a spec section. Trim or promote them while drafting; they are not contracts.

### 2. Technical Spike Questions

- How can a choice reference a shared assumption in existing free-form notes or project decisions?
- How should a reviewer distinguish recorded dependents from possible matches in prose?
- Which missing sources, ambiguous identities or broken links limit a review?

### 3. Proposed Design & Impact

#### Planning decisions

- Keep optional links beside choices in existing notes or project decisions. A direct link says
  which assumption or earlier decision the choice depends on and points to that exact source.
  Use a full document ID or an ID-free note's path, with a heading or quoted statement as needed.
  In one note or live conversation, a unique local label suffices. Use an explicit relation such as `Depends on` without prescribing punctuation.
- For example, a note calls the subsecond expectation `Import duration`. Two entries say
  “Defer cancellation. Depends on `Import duration`” and “Omit progress. Depends on `Import duration`”.
  A file-format choice in the same note records no such dependency.
- On request or when evidence challenges a premise, inspect the supplied and relevant retained
  sources within scope. Start with the active conversation or validated current context and the
  notes and decisions they identify. On resume, recheck the source and applicability before relying
  on a link. A stale checkpoint is a hint. No workspace, new file or trial log is required.
- Report each current choice that explicitly depends on the premise, citing the choice and the
  premise and explaining the consequence. A minute-long import may need both a way to cancel
  and progress feedback. Do not infer further dependencies through those choices.
- Separate possible prose matches from confirmed dependencies. Report unresolved links for missing,
  ambiguous, stale or conflicting evidence. Name the records examined and any coverage gaps,
  including when no direct link resolves. Never infer project-wide absence from a limited review.
- The report alone changes no decision, task, queue or work status and starts no work.
  Continue any independently authorized work under its existing instructions.

Keep one procedure in the Adaptive skill's references and make it reachable during immediate
work and resume. The proposed four-field workspace header and free-form body are a compatibility
constraint only. This change introduces no workspace, parser, registry, command or feature edge.

### 4. Lifecycle & Retirement Criteria

Exercise the guidance against fixed notes and compare the actual report with these expectations.
Record the inputs, report and before/after state in Development. Text checks alone cannot show
that the Host interpreted a link correctly.

1. On changed measurements, recover exactly the cancellation and progress choices with sources
   and distinct reasons. Exclude the file-format choice and a choice linked only to cancellation.
2. On request, distinguish a possible prose match and unresolved references (broken link, duplicate
   label, stale source). With only these records, report zero confirmed matches and the limits.
3. Use the same example in conversation without a workspace. Repeat from retained evidence in a
   fresh context without relying on that conversation. Report any unavailable evidence.
4. Verify that review alone left the records, decisions, work status and queue unchanged and started
   no work. Removing the guidance leaves existing notes readable without migration.

