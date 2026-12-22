---
id: PROP-adaptive-decision-tracking
title: Trace Adaptive choices affected by a changed assumption
summary: Use optional direct links to explain which retained choices need review and disclose missing coverage without reopening work.
status: draft                         # draft | reviewing | accepted
created_at: 2026-12-22
target_area: delivery/
priority: high                        # critical | high | medium | low
size: M                               # advisory estimate, gates nothing: S | M | L | XL (dependent waves)
planning_effort: medium               # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
milestone: MS-unified-development
boundaries:
  owns:
    - delivery/
  excludes:
    - docs/decisions/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
decomposed_from: PROP-shared-development-backlog
workflow: sdd-proposal
---

# [PROP-adaptive-decision-tracking] Trace Adaptive choices affected by a changed assumption

## 1. Background & Hypothesis

`CAP-DLV-adaptive-development` §3 rule 23 and §4 “Product notes and resume” preserve useful
alternatives and reopening conditions. A later change to one assumption can affect several choices.
Optional direct links let the Host explain which recorded decisions need another look.

For example, a team defers import cancellation because imports finish within a second.
That assumption also informs the choice to omit progress reporting. If new measurements
show minute-long imports, surface both choices for review. Keep an unrelated file-format
choice intact. Reconsideration alone changes neither an accepted decision nor the backlog.

## 2. Technical Spike Questions

- How can a choice reference a shared assumption in existing free-form notes or project decisions?
- How should a reviewer distinguish recorded dependents from possible matches in prose?
- Which missing sources, ambiguous identities or broken links limit a review?

## 3. Proposed Design & Impact

Use optional structured links for significant choices. On request or changed evidence, report
every directly linked choice in the inspected records with its source and reason. Distinguish
prose suggestions from recorded links. State coverage limits even when there are no matches.
Support immediate work with no workspace and retained notes after context rotation.
Keep the four-field Adaptive spec header and free-form body. Require no global graph or extra
record for trials. Never change decisions, reopen tasks or start work through this review.

## 4. Lifecycle & Retirement Criteria

Verify both affected choices and the unrelated choice in the example. Exercise a broken link,
an empty result and immediate work. Repeat the review from retained evidence and confirm
unchanged decisions, work status and queue. Removing the guidance must leave the notes readable.
