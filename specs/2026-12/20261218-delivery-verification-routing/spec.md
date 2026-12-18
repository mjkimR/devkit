---
id: SPEC-delivery-verification-routing
title: Verify delegated work and route delivery requests consistently
summary: Detect support-role staging and residual handoff links, make worker validation explicit, rank idle work at one base commit and route playbooks by invocation source.
status: in-progress
created: 2026-12-18
related_capabilities: [CAP-DLV-delivery-roles, CAP-DLV-proposal-handoff, CAP-DLV-backlog-and-milestones, CAP-HARN-agent-guidance, CAP-DIST-context-and-playbooks]
related_usecases: [UC-route-development-intent]
workflow: sdd-spec-feature
---

# [SPEC-delivery-verification-routing] Verify delegated work and route delivery requests consistently

## 1. Problem Statement & Motivation

A working-tree comparison can miss staging. An inspection exit can hide incomplete checks. Handoff can leave
unreported links. Mixed revisions and ambiguous playbook cues can direct an agent to the wrong work.

## 2. User Stories

- **US-1** As a Host, I need evidence of delegated changes and outstanding handoff repairs before accepting work.
- **US-2** As a maintainer, I need reproducible recommendations and the exact procedure I invoked
  (`UC-route-development-intent`).

## 3. Non-Goals

**Scope Excluded** Changes to approvals, Adaptive selection, ranking order, automatic link rewrites, Git authority,
package dependencies and public command signatures.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Read-only delegation
- **Given** a checkout with existing staged and unstaged edits
- **When** a support role, lens batch or retry stages another version without changing working bytes
- **Then** reject the result on a logical index difference even for Scout, preserve edits and accept unchanged
  HEAD, index and allowed working-tree comparisons.

### [AC-02] Worker inspection
- **Given** a committed return
- **When** the Host validates it
- **Then** default to inspection, allow equivalent ordinary checks, require an additive rerun for verified missing
  wave paths and hold dirty or failed ranges. A not-run check cannot pass even at exit zero.

### [AC-03] Residual link review
- **Given** a handoff with reference definitions, fenced examples, moved or merged materials and current feedback
- **When** a target resolves into the removed proposal from its source
- **Then** include its file and line in the unresolved report without rewriting it or failing ordinary success.
  Exclude unrelated sibling targets and existing historical exclusions. Review examples before deciding on edits.

### [AC-04] Stable idle recommendations
- **Given** local edits or a moving base during navigation
- **When** ranking idle work after live diagnostics
- **Then** resolve one local base commit before enumeration and report ref and SHA. Use that SHA for every
  namespace, history, milestone, ordering and dependency input without fetching.

### [AC-05] Playbook invocation
- **Given** an invoked ID or alias, explicit exact schedule or confirmed offer
- **When** selecting a procedure
- **Then** retrieve its canonical result by exact lookup, load required context and effective source, verify
  prerequisites and classify before execution under existing gates. Never substitute a ranked result on failure.
  An ID question or remediation grants no execution. Keep prescribed remediation lookup, explicit discovery and
  one bounded ordinary intake search separate.
