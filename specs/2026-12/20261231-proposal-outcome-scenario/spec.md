---
id: SPEC-proposal-outcome-scenario
title: Check a proposal’s purpose from the caller’s starting point
summary: Trace one realistic path from the caller’s available inputs to the promised result. Identify when a design moves the burden back to the caller or leaves no supported way to succeed.
status: planned
created: 2026-12-31
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-proposal-outcome-scenario] Check a proposal’s purpose from the caller’s starting point

## 1. Problem Statement & Motivation

Handed off from proposal PROP-proposal-outcome-scenario on 2026-12-31.
- **Preserved Materials**: `docs/reference/materials/2026-12/20261231-proposal-outcome-scenario`
- Target Docs Blueprint: `PROP-proposal-outcome-scenario-target` (Living Spec targets for this plan and reconcile.md)

**Purpose.** Help project owners and agents catch designs that grow more complicated while losing the
benefit the requester wanted. A proposal can keep the original goal in writing and still require the
caller to supply the very thing they needed help finding. Assumed: Surface that gap before approval
using the existing Planning and review steps.

### 1. Background & Hypothesis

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

- **US-1**: As a developer/agent, I want to implement Check a proposal’s purpose from the caller’s starting point so that system capabilities are extended.

## 3. Non-Goals

No new stage, reviewer, approval, form, global checklist, CLI flag or mandatory live experiment.
Keep direct acceptance and existing severity rules intact. Leave the working-context design,
runtime integration, its milestone and successor proposals to their own owners.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Identify the missing step in recovery

A returning Host has a checkout, stable native thread and general instructions. It lost the task ID,
assignment details including exact scope, and receipt. The latest private correction says to leave
the index untouched. With no independent source, identify what prevents the first read. Withhold
private notes and count the refusal only as protection. Repeat with an accessible, current,
authorized handoff supplying all missing facts. Credit that explicit route and state who verifies
the handoff on each recovery. Removing only the receipt must leave the original loss unproven.
Keep protection against reassignment, sibling disclosure and stale writes in both cases.
Reading the correction grants no authority to resume work.

### [AC-02] Apply the same reasoning outside recovery

A read-only collaborator needs to find the report for a failed build from its run URL. A proposed
lookup takes a report ID available only inside the report. Flag the circular input even if all
invalid IDs are safely rejected. Repeat with the ID exposed on the accessible run page. Accept
that route without requesting broader permissions or another review.

### [AC-03] Preserve the outcome through the existing workflow

Before editing the two prompts, read `global/intent/agent-autonomy` and
`global/intent/human-interaction`, Priority and Left open, and `ADR-delegated-work-control` §4.
Extra checking effort is acceptable to preserve the user's result. Leave methods and presentation
open. Keep direct acceptance, Adaptive discretion and existing approvals unchanged.

Exercise author-only Planning and a Challenger review on AC-01 and AC-02. Compare each judgment
with the replay in `MAT-proposal-outcome-scenario`. Supply the disputed input in a fixture, then
remove it. Check a proposed fix against the original loss and the narrower case it fixes.
Verify the carried acceptance text and IDs with the existing body conversion.

If the only supported result is narrower, keep the purpose and show the user the old result,
proposed result and reason in the existing question round before acceptance. Check
`CAP-DLV-proposal-planning#purpose-change` and `CAP-DLV-proposal-planning#purpose-shown-at-acceptance`.
If an authorized source restores the agreed result, the agent can choose that method within scope.
An ordinary edit with all inputs available needs no additional artifact or user question.

## 5. Carried Proposal Notes

Sections of the proposal that did not map to a spec section. Trim or promote them while drafting; they are not contracts.

### 2. Technical Spike Results

The existing handoff preserves a starting condition written in an acceptance scenario.
Planning ran the body conversion on this proposal and compared all three scenarios and IDs.
A condition left only in design notes would stay in notes. See `CAP-DLV-proposal-handoff` §4.2
and the replay in `MAT-proposal-outcome-scenario`.

The source matters more than the number of fields. The returning Host can derive the checkout.
It cannot derive the original request from a thread ID. A read-only collaborator can use a report
ID shown on the build page. An ID found only inside the desired report blocks the lookup.

### 3. Proposed Design & Impact

#### Start one step before the prepared example

Use the request to identify the condition that makes the improvement valuable. Keep inferred
conditions distinct from the requester's commitments. For example, forgetting the task ID motivated
the recovery request. Losing all independent assignment evidence as well tests its limits.

In Planning, reuse one acceptance scenario when the outcome depends on information, access or
ability that the caller could lack. Keep that starting condition in the scenario. Before collecting
questions, trace the path to the first useful result. Where does the caller get each disputed input
at the point of use? A test that supplies it establishes only the later steps. A safe refusal can
prove isolation while leaving the requested recovery unresolved.

If a fallback becomes routine, compare its repeated cost and result with the intended improvement.
Separate one-time setup and exceptional recovery. If the last route disappears, try a simpler
alternative under the same constraints. Fix what lies within the assignment. If a different purpose
is needed, keep the original and use the existing question round under
`CAP-DLV-proposal-planning#purpose-change`. Leave the user in control of any narrower outcome.

When a Challenger participates, independently remove prepared inputs the caller could lack.
After a fix the author checks both the original scenario and the case the fix addressed.
Keep the final purpose comparison at every effort, including turns without a Challenger.

#### Planning decision

I compared two changes to the existing purpose guidance.

| Option | Effect on the replay | Maintenance |
| --- | --- | --- |
| Minimal change, ask only the author where the input comes from | Exposes the initial gap. A review can still close the lost-receipt case without testing the original loss. | One instruction, reversible locally. |
| Selected structure, one scenario and a short challenge to its assumptions | Author and reviewer can each identify the gap. The same scenario reaches Development. | Two role-specific prompts use one example. No duplicate procedure or new record. |

The second option addresses the missed comparison at `76a6293c2`. The added review effort serves
the existing discretion and attention priorities in `ADR-delegated-work-control` §4. The author
chooses how to establish a source. The reviewer checks that choice independently. The comparison
in `MAT-proposal-outcome-scenario` explains why a longer procedure adds no distinction in either case.

### 4. Lifecycle & Retirement Criteria

Use the existing Planning and Challenger guidance and its tests. Compare what reviewers can conclude
before and after the guidance change with the same examples. Retain the shorter wording if both
identify the missing input, preserve the safety constraint and accept the valid control. Remove
duplicated guidance when one existing instruction covers the case. The historical analysis stays
on demand and need not be read on unrelated work.

