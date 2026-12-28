---
id: PROP-<slug>
title: Proposal Title (e.g., Pre-action Hook Context Advisor)
summary: "One or two English sentences: what this proposal changes and why"   # required, English; quote it, it may contain ": "
status: draft                         # draft | reviewing | accepted
created_at: YYYY-MM-DD
target_area: behavior/capabilities/<area>/      # Target capability area on graduation: an existing area, docs-root or repository path (e.g., governance/)
priority: high                        # critical | high | medium | low (estimated priority)
size: M                               # advisory estimate, gates nothing; anyone may revise it: S | M | L | XL
# S: one wave with one leaf. M: one wave. L: two or three dependent waves. XL: four or more dependent waves,
#    including a single serial migration. Count dependent waves only; the orchestrator chooses the leaf count.
# milestone: MS-<slug>                # direct PROP membership only; never carried to spec.md
# depends_on: [PROP-foundation, SPEC-parser] # exact prerequisite anchors; omit when empty
boundaries:                           # declared scope impact (owns) and excluded scope (excludes), carried to the spec
  owns:                               # existing paths (RULE-proposal-boundaries); a path to create: its nearest existing parent
    - behavior/capabilities/<area>/
  excludes:                           # a document ID rename owns, never excludes, the ADRs, PADRs and specs/**/feedback/ files citing the old ID: devkit rules fix rewrites them
    - docs/direction/decisions/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
planning_effort: medium               # low | medium | high: Planning activity-effort hint
dev_effort: medium                    # low | medium | high: Development activity-effort hint
# supersedes: PROP-<old-slug>         # close by supersede: the accepted proposal this draft replaces
# needs_decompose: true               # Backlog splits this draft before Planning starts
---

# [PROP-<slug>] Proposal Title

**Purpose.** <!-- Two to four plain sentences, written from the request before the rest: who should be better off, what
improves for them, and what result would follow the text below and still miss the point. Leave the solution out unless
the requester asked for it. Start each part the requester did not say or confirm with "Assumed:". -->

## 1. Background & Hypothesis
<!-- What goes wrong today, with evidence. Add a hypothesis only where the outcome is uncertain. -->

## Source feedback (when this proposal receives feedback)
<!-- List full FB IDs and the scope this work receives; keep these references in the handed-off spec. Promotion
closes the feedback by handing it to follow-up work; the source stays promoted when that work finishes.
Resolution closes a verified direct fix without promotion. Omit this section when there is no source. -->

## 2. Technical Spike Questions
<!-- Only questions whose answers can change the design. -->
- **Q1**: 
- **Q2**: 

## 3. Proposed Design & Impact
<!-- Describe expected architectural design, CLI commands, and structural impact -->

<!-- Add the optional level-two `## Non-Goals` section here to carry exclusions into the spec's Non-Goals.
Exclusions nested under Proposed Design & Impact stay in Carried Proposal Notes. -->

## 4. Lifecycle & Retirement Criteria
<!-- Before review, check that each settled decision has a scenario under the level-two heading
`## Acceptance Criteria`. Use one heading such as `### [AC-01] Keep the choice of method` per scenario.
Give the trigger, protected outcome, accepted cost, open choices, original clause to read before editing
and observable check. For an assessed option, distinguish the commitment or evidence gap,
current execution limit and open means. Give any condition for adoption.
Follow "Carry a decision into a Unit" in `.devkit/managed/development/context/settled-decisions.md`. -->
<!-- 
- On Acceptance: recorded with devkit spec proposal accept-plan after Planning, or devkit spec proposal accept --direct for an eligible draft in Backlog; handed off to a spec bundle on dev-<slug>; the proposal is deleted there and its decisions become ADRs
- On Rejection: no worker runs and status: rejected is never written on the base; one base commit deletes the proposal and keeps what is still useful (the rejection ADR when the rejection is lasting, research, open feedback, the prerequisite disposition) with the user's decision and reason as a decision sentence in its message; then devkit worktree finish plan-<slug> --discard deletes the Planning branch unmerged
-->
