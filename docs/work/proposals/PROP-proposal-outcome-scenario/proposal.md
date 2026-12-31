---
id: PROP-proposal-outcome-scenario
title: Check a proposal’s purpose from the caller’s starting point
summary: Trace one realistic path from the caller’s available inputs to the promised result. Identify when a design moves the burden back to the caller or leaves no supported way to succeed.
status: reviewing
created_at: 2026-12-31
target_area: delivery/
priority: medium
size: M
planning_effort: medium
dev_effort: medium
boundaries:
  owns:
    - delivery/
  excludes:
    - docs/direction/decisions/
    - distribution/
task_kind: feature
workflow: sdd-proposal
---

# [PROP-proposal-outcome-scenario] Check a proposal’s purpose from the caller’s starting point

**Purpose.** Help project owners and agents catch designs that grow more complicated while losing the
benefit the requester wanted. A proposal can keep the original goal in writing and still require the
caller to supply the very thing they needed help finding. Assumed: Surface that gap before approval
using the existing Planning and review steps.

## 1. Background & Hypothesis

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

## 2. Technical Spike Questions

- Can an existing acceptance scenario carry the caller's starting conditions through handoff without
  extra fields or repeated prose? Try the recovery case and one unrelated example below.
- Which missing prerequisites change the promised result, and which are ordinary setup already
  available to the caller? Compare cases with and without an independent source for the same input.

## 3. Proposed Design & Impact

### Follow one representative use from the request

When success depends on what a caller knows, can access or can do, keep the decisive starting condition
next to the problem in the draft. Mark inferred parts of the purpose under the existing `Assumed:`
convention. Reuse an example from the request when available. At Planning, make that example an
acceptance scenario or point to one already covering it. A sentence can suffice.

> After the agent loses the task ID and scope, what can it still use to recover the latest correction
> before its next action? A current handoff may supply them. Show who has it and when.

Trace the first useful result from that starting point. For each consequential new prerequisite,
identify a source the caller can reach at that step. Check setup once, work repeated on every use
and exceptional recovery separately. Keep safeguards tied to the failure they prevent. A private
read may need identity checks even when a later write has its own authorization check.

### Revisit a design when evidence changes its value

If the last viable route disappears, a fallback becomes the ordinary route or the caller must now
reconstruct the desired output, compare a simpler or narrower option against the same scenario.
Report what each option delivers, who supplies missing information and any recurring burden.
A conditional route with no demonstrated environment stays unverified. A safe refusal is evidence
for protection. Record whether the original outcome remains reachable separately.

Fix a reversible choice within scope. If the promised improvement must change, use the existing
purpose-change question with the old outcome, proposed outcome and reason
(`CAP-DLV-proposal-planning#purpose-change`). Preserve decisions already made by the user.

### Reuse the same example during review

When a Challenger participates, try the scenario without the author's prepared inputs. After a
proposed fix, replay the original loss as well as the newly fixed case. The Planning author makes
the same comparison at every effort. Carry the scenario into Development through the ordinary
acceptance criteria. A test that starts after the disputed step can still verify the rest of the path.

## Non-Goals

No new stage, reviewer, approval, form, global checklist, CLI flag or mandatory live experiment.
Keep direct acceptance and existing severity rules intact. Leave the working-context design,
runtime integration, its milestone and successor proposals to their own owners.

## 4. Lifecycle & Retirement Criteria

Use the existing Planning and Challenger guidance and its tests. Compare what reviewers can conclude
before and after the guidance change with the same examples. Retain the shorter wording if both
identify the missing input, preserve the safety constraint and accept the valid control. Remove
duplicated guidance when one existing instruction covers the case. The historical analysis stays
on demand and need not be read on unrelated work.

## Acceptance Criteria

### [AC-01] Identify the missing step in recovery

Start with only the checkout, native thread and general instructions. Remove the task ID, scope and
receipt. With no verified assignment channel, identify the missing independent source before crediting
recovery. Keep private notes withheld. Repeat with a reachable, authorized handoff supplying the
missing facts. Credit the explicit route for that case and state its recurring cost. Losing only
the receipt must not stand in for losing the task ID.

### [AC-02] Apply the same reasoning outside recovery

A read-only collaborator needs to find the report for a failed build from its run URL. A proposed
lookup takes a report ID available only inside the report. Flag the circular input even if all
invalid IDs are safely rejected. Repeat with the ID exposed on the accessible run page. Accept
that route without requesting broader permissions or another review.

### [AC-03] Preserve the outcome through the existing workflow

Exercise author-only Planning and a Challenger review. In both, a fixture that supplies the missing
input must leave the first step unproven. Recheck a fix against the starting conditions. Follow the
example into the handed-off acceptance criteria without adding a required field. When every route
would narrow the agreed outcome, present the difference through the existing question round.
An ordinary edit whose inputs are already available needs no additional artifact or user question.
