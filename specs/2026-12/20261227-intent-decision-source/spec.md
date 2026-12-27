---
id: SPEC-intent-decision-source
title: Record recurring human decisions directly in Intent
summary: Use Intent for recurring human choices, reserve ADRs for durable technical rationale and keep existing decision evidence and contract keywords readable.
status: in-progress
created: 2026-12-27
related_capabilities: [CAP-DOCS-documentation-ownership, CAP-DOCS-document-model, CAP-DLV-delivery-workflows, CAP-DLV-proposal-planning]
related_usecases: [UC-plan-and-hand-off-a-proposal, UC-handle-delivery-problems-and-exceptions, UC-resolve-stale-activity-branches, UC-route-development-intent]
workflow: sdd-spec-feature
---

# [SPEC-intent-decision-source] Record recurring human decisions directly in Intent

## 1. Problem Statement & Motivation

The owner wants agents to use an explicit recurring human choice from its Intent
without requiring a second record of the same answer. Capture the decision maker,
scope, rationale, accepted cost, freedoms and any change basis to the extent stated.
Keep agent explanations distinct. Retain ADRs for lasting technical rationale and
preserve the authority of existing sources, including partial replacements.
Keep MUST, SHOULD and MAY in current contracts. Prefer rule links in new ADRs
where repeating a keyword adds no information. Migrate by topic as decisions change.

## 2. User Stories

- **US-1** As a project owner, I want my answer to guide later cases without confirming it twice.
- **US-2** As a developer, I want to find the original choice and the current rule even after a task ends.

## 3. Non-Goals

**Scope Excluded**. No change to the parser, query, workflow commands, permissions or viewer.
No bulk conversion of earlier records. Changing the recording duties requires an ADR before implementation.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] A direct decision and a cited one

- **Given** an explicit future decision by the owner or an existing ADR-backed decision under `ADR-intent-records` §4
- **When** an author applies the owner's instruction in this task to record the answer
- **Then** each form produces four active passages with no notices in SDD and Adaptive. The direct form needs zero ADRs and names who chose what, where and why, accepted cost and freedoms to the extent stated. Keep unstated bounds explicit. Examples add no authority.

### [AC-02] Read and revise within authority

- **Given** `ADR-human-decision-authority` §4 and `ADR-decision-ledger` §4
- **When** an agent applies or changes a priority
- **Then** the agent starts from contracts and relevant Intent, checks cited sources, conflicts, uncertain or changing decisions and needed rationale, preserves untouched clauses and reports gaps. Only explicit authorization changes a protected choice. No inference, gate or one-off choice grants future consent.

### [AC-03] Keep the answer across delivery

- **Given** the recording and session limits of `ADR-decision-context` §4 and the user's authorization to remove mandatory pairing
- **When** Planning hands off, work is rejected, abandoned or closed, or a spec, session or Adaptive task ends
- **Then** one record survives without depending on the work log. Verify `UC-plan-and-hand-off-a-proposal`, `UC-handle-delivery-problems-and-exceptions`, `UC-resolve-stale-activity-branches` and `UC-route-development-intent`. Sessions keep a separate commit and escalate changes to current rules or ADR decisions. Independent approvals still apply.

### [AC-04] Keep the reason and link the rule

- **Given** the owner's instruction in this task and `CAP-DOCS-document-model#outcome-traces`
- **When** authors decide whether to write an ADR or PADR and trace a restated clause
- **Then** durable technical rationale missing elsewhere warrants a record. Counting options alone does not. Preserve required supersessions and exceptions. Verify a terminal rule trace and a legacy keyword trace each return exactly one intended target. Contract strength stays with the capability, invariant or architecture.
