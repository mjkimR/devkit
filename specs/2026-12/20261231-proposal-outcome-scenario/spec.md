---
id: SPEC-proposal-outcome-scenario
title: Check a proposal’s purpose from the caller’s starting point
summary: Trace one realistic path from the caller’s available inputs to the promised result. Identify when a design moves the burden back to the caller or leaves no supported way to succeed.
status: in-progress
created: 2026-12-31
related_capabilities: [CAP-DLV-proposal-planning, CAP-DLV-delivery-roles]
related_usecases: [UC-plan-and-hand-off-a-proposal]
workflow: sdd-spec-feature
---

# [SPEC-proposal-outcome-scenario] Check a proposal’s purpose from the caller’s starting point

## 1. Problem Statement & Motivation

**Purpose.** Help project owners and agents catch designs that grow more complicated while losing the
benefit the requester wanted. A proposal can keep the original goal in writing and still require the
caller to supply the very thing they needed help finding. Surface that gap before approval
using the existing Planning and review steps.

### Background

An agent recovering after compaction may have the checkout and thread but have forgotten the task ID.
The first working-context draft asked for recovery in that situation. Later, a successful test supplied
the task, request and exact scope in advance. It showed what a confirmed caller could read. It left
open how a returning caller could get confirmed. The same design correctly refused ambiguous reads.

See `MAT-proposal-outcome-scenario` for the dated comparison, the limits of the evidence and a replay.
The example concerns one design snapshot. It makes no claim about the current release.

Planning already compares the proposal with its purpose at every effort, and the Challenger already
checks whether delivery would help its intended users
(`CAP-DLV-proposal-planning#purpose-compared-before-the-turn-ends`,
`CAP-DLV-delivery-roles#purpose-challenge`). The risk is that both start their review *after* an
important prerequisite has been met. Starting one step earlier should expose that dependency while
the design is still cheap to change.

## 2. User Stories

- **US-1** As a proposal author, I want to test the promised benefit with what the caller can
  obtain, so I can repair a gap before asking the user to accept the proposal.
- **US-2** As a Challenger, I want to test the starting assumptions independently, so a successful
  example with prefilled inputs cannot hide an unreachable result.
- **US-3** As a project owner, I want to decide whether a narrower outcome is acceptable while
  leaving the method to the agent in `UC-plan-and-hand-off-a-proposal`.

## 3. Non-Goals

**Scope Excluded**

No new stage, reviewer, approval, form, global checklist, CLI flag or mandatory live experiment.
Keep direct acceptance and existing severity rules intact. Leave the working-context design,
runtime integration, its milestone and successor proposals to their own owners.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Identify the missing step in recovery

- Given a returning Host who still has the checkout, stable native thread and general instructions,
  but lost the task ID, assignment details including exact scope, and receipt. A private correction
  says to leave the index untouched.
- When the Host has no independent source for the missing facts.
- Then identify what prevents the first read. Withhold private notes and count the refusal only as
  protection. Repeat with an accessible, current, authorized handoff supplying all missing facts.
  Credit that explicit route and state who verifies the handoff on each recovery. Removing only the
  receipt must leave the original loss unproven. Keep protection against reassignment, sibling
  disclosure and stale writes in both cases. Reading the correction grants no authority to resume
  work.

### [AC-02] Apply the same reasoning outside recovery

- Given a read-only collaborator who needs to find the report for a failed build from its run URL.
- When a proposed lookup takes a report ID available only inside the report.
- Then flag the circular input even if all invalid IDs are safely rejected. Repeat with the ID
  exposed on the accessible run page. Accept that route without requesting broader permissions or
  another review.

### [AC-03] Preserve the outcome through the existing workflow

- Given the two existing prompts, read before editing `global/intent/agent-autonomy` and
  `global/intent/human-interaction`, Priority and Left open, and `ADR-delegated-work-control` §4.
  Extra checking effort is acceptable to preserve the user's result. Leave methods and presentation
  open. Keep direct acceptance, Adaptive discretion and existing approvals unchanged.
- When verifying the change, exercise author-only Planning and a Challenger review on AC-01 and
  AC-02.
- Then compare each judgment with the replay in `MAT-proposal-outcome-scenario`. Supply the disputed
  input in a fixture, then remove it. Check a proposed fix against the original loss and the
  narrower case it fixes. Verify the carried acceptance text and IDs with the existing body
  conversion.

If the only supported result is narrower, keep the purpose and show the user the old result,
proposed result and reason in the existing question round before acceptance. Check
`CAP-DLV-proposal-planning#purpose-change` and `CAP-DLV-proposal-planning#purpose-shown-at-acceptance`.
If an authorized source restores the agreed result, the agent can choose that method within scope.
An ordinary edit with all inputs available needs no additional artifact or user question.
