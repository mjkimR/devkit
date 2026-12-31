---
id: PROP-context-corrections
title: Keep delegated work aligned with user corrections
summary: Apply corrections to affected assignments and detect results produced under superseded instructions.
status: reviewing
created_at: 2026-12-31
target_area: distribution/
priority: high
size: M
planning_effort: medium
dev_effort: medium
boundaries:
  owns:
    - distribution/
    - delivery/
  excludes:
    - docs/direction/decisions/
task_kind: feature
workflow: sdd-proposal
depends_on: [SPEC-agent-working-context]
---

# [PROP-context-corrections] Keep delegated work aligned with user corrections

**Purpose.** When the user changes direction during delegated work, the Host and affected agents can recognize
which steps need another look. Unrelated work can continue, and an old result cannot silently override the correction.

## 1. Background & Hypothesis

A Host asks A to implement X and B to investigate an unrelated issue. The user replaces X with Y while A is
working. Even a faithful recovery of A's private notes could send A back to X. The same risk exists if A
finishes before compaction and reports afterward.

## 2. Technical Spike Questions

- What evidence lets the Host tell which instruction a report or retained finding relied on?
- Where can the Host reach an active delegate before its next step? What remains under Host review
  when the agent host cannot interrupt an action or identify the origin of a message?

## 3. Proposed Design & Impact

Extend the correction recorded in `SPEC-agent-working-context` to concurrent assignments. A single
working context suffices.

1. The Host identifies which tasks, investigations or assignments the correction affects. When scope
   is uncertain, hold only potentially affected work for clarification. Let unrelated work continue.
2. Where supported, send the affected delegate the change promptly. Otherwise the Host holds further
   delegation or use of its work at the next boundary it controls. On refresh, show the changed instruction
   and the next verification step. An old checkpoint cannot overwrite the correction.
3. Before using a report, the Host checks the original brief and evidence against the current instruction.
   Apply this to ordinary messages as well as recorded results. A later refresh does not make earlier work
   current. Revalidate stale or unattributed results and retain independently valid evidence.
4. Reassess conclusions already carried into the parent when their assumptions change. Use the retained
   source and scope even if the investigation has ended. Flag uncertain findings before presenting them
   as usable to a returning Host or a replacement delegate.

## Non-Goals

Exclude a mandatory revision protocol, automatic interception of messages or shell commands, guaranteed
immediate cancellation, reversal of completed effects and changes to workflow approval authority.

## 4. Lifecycle & Retirement Criteria

Change X to Y while A implements X and B investigates an unrelated issue. With no hook or compaction,
observe the Host's next opportunity to notify A or hold its work. Repeat with compaction. Deliver A's
old report after refresh and attempt a stale checkpoint. Verify Y survives, the Host rechecks the report
and B continues. Repeat with a task-wide change, uncertain scope and a replacement delegate.

Change a premise after the Host has accepted a finding and discarded the investigation details. Verify
that recovery flags the affected conclusion and keeps unrelated evidence usable. Identify which checks
the Host performed and which devkit enforced.
