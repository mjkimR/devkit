---
id: SPEC-intent-decision-source
title: Record recurring human decisions directly in Intent
summary: Use Intent for recurring human choices, reserve ADRs for durable technical rationale and keep existing decision evidence and contract keywords readable.
status: planned
created: 2026-12-27
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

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

- **US-1**: As a developer/agent, I want to implement Record recurring human decisions directly in Intent so that system capabilities are extended.

## 3. Non-Goals

1. **Scope Excluded**: <what this change will not do>

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] <scenario>
- **Given** <precondition>
- **When** <action>
- **Then** <expected result>
