---
id: SPEC-adaptive-reference-priority
title: Use applicable evidence before adaptive trials
summary: Prioritize existing solutions and stop optional exploration when the next decision is settled.
status: in-progress
created: 2026-12-28
related_capabilities: [CAP-DLV-adaptive-development]
related_usecases: [UC-advance-an-idea]
workflow: sdd-spec-feature
---

# [SPEC-adaptive-reference-priority] Use applicable evidence before adaptive trials

## 1. Problem Statement & Motivation

**Purpose.** Save the product owner's time and tokens when Adaptive agents can learn from established
solutions. Large tasks multiply the cost of rediscovering a method or repeating a check across agents and batches.

The owner expanded the session to record this priority in Intent and apply it throughout Adaptive work.
Adopting that decision in the active capability requires spec depth. The session edits to `SKILL.md` and
`references/evidence-and-iteration.md` carry forward.

## 2. User Stories

- **US-1** As the owner delegating an outcome in `UC-advance-an-idea`, I want agents to reuse trustworthy
  solutions so they spend experimental effort only where it can change the decision.
- **US-2** As an agent, I want to recognize local exceptions and preserve required checks so that I can
  still deliver a verified result even when external evidence is incomplete.

## 3. Non-Goals

1. **Scope Excluded** — Search quotas, numeric valuations, mandatory web access, extra records for each
   trial, changes to authorization, CLI behavior, orchestration gates or SDD task execution.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Carry the owner's priority into Adaptive work

- **Given** the owner's decision in this task to favor learning from existing solutions, with no cost bound stated,
- **When** an agent looks up `CAP-DLV-adaptive-development` in adaptive mode,
- **Then** the lookup shows `global/intent/adaptive-evidence` with the priority, rationale, exceptions and freedom
  to choose sources and methods under `global/intent/adaptive-delegation` §Priority.

### [AC-02] Settle general questions with applicable evidence

- **Given** a clear fix or an uncertain method with a reliable upstream answer for the relevant version and conditions,
- **When** the Host selects the next action under `CAP-DLV-adaptive-development#upstream-investigation`,
- **Then** the instructions direct a clear fix straight to implementation and favor applicable external evidence
  for the uncertain method before starting or delegating trials. Once the answer settles the choice, both paths
  proceed without another search or speculative trial.

### [AC-03] Isolate the uncertainty that remains

- **Given** conflicting, inadequate or inaccessible sources, or a question specific to local conditions,
- **When** the Host chooses how to resolve it under `ADR-adaptive-trial-evidence` §4,
- **Then** the guidance allows local evidence directly and favors the cheapest authorized probe that can
  distinguish the remaining choices. Private inputs stay local and third-party reuse still requires eligibility.

### [AC-04] Avoid repeated exploration across assignments

- **Given** a settled choice whose evidence still applies and a new delegate, batch or competing approach,
- **When** the Host continues work under `CAP-DLV-adaptive-development#pruning`,
- **Then** the guidance carries the relevant evidence forward, skips optional work unable to change the next
  action and allows reconsideration when changed evidence or conditions affect the choice.

### [AC-05] Protect the requested outcome

- **Given** a requested experiment, a gain claim or required verification on retained work,
- **When** the method is already settled,
- **Then** the guidance preserves the requested work, comparable measurements for claims, required checks
  and representative use or explicit gaps under `ADR-adaptive-trial-evidence` §4. No additional optional
  check is recommended solely to build confidence.
