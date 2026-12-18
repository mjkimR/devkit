---
id: PROP-adaptive-task-entry
title: Run an explicit adaptive task in an SDD project
summary: "Let users start, resume and finish one adaptive task while the project continues to default to SDD. Keep project checks and existing SDD obligations intact."
status: reviewing
created_at: 2026-12-18
target_area: capabilities/delivery/
priority: high
size: M
planning_effort: medium
dev_effort: medium
milestone: MS-adaptive-development-overhaul
depends_on: [SPEC-task-approach-policy]
boundaries:
  owns:
    - packages/devkit-adaptive/
    - docs/capabilities/delivery/CAP-DLV-adaptive-development.md
    - docs/usecases/delivery/UC-advance-an-idea.md
    - guides/INSTALL_GUIDE.md
  excludes:
    - packages/devkit-spec/
    - packages/devkit-dist/
task_kind: feature
workflow: sdd-proposal
---

# [PROP-adaptive-task-entry] Run an explicit adaptive task in an SDD project

## 1. Background & Hypothesis

An SDD team wants to try `/adaptive-dev Cut test time in half without losing coverage` while a separate
feature follows SDD. The adaptive entry currently stops and points to the shared setting when it sees SDD
(`packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/skills/adaptive-dev/SKILL.md:10-14`).

If the entry uses the task choice from `SPEC-task-approach-policy`, the team can deliver the improvement
under adaptive development without changing how anyone starts or completes unrelated work.

## 2. Technical Spike Questions

- How does the Host distinguish a new explicit request from a continuation of an SDD task when both
  approaches are available in one checkout?
- How can a returning Host match the task to the right worktree and current facts when another task has
  advanced the branch? The Host owns the current context under
  `docs/capabilities/delivery/CAP-DLV-adaptive-development.md:129-132`.

## 3. Proposed Design & Impact

- On explicit new entry, resolve the task before product actions. Accept an adaptive choice with either
  project default. Preserve the ordinary adaptive path for projects using only adaptive development.
- Carry the choice into follow-ups, worker assignments and resumed batches. Use the same extension routes,
  task and batch checks, project and document checks, review and landed-result verification.
- Keep current facts for resume. Do not use their presence to route a new request. Stop on conflicting
  task identity before writing or overwriting context. Give the user the matching resume path when known.
- Leave the project's configuration and existing SDD records intact. Bound SDD artifacts retain their
  checks. No implicit Unit, approval envelope, adoption procedure or final SDD handoff is required.

## 4. Lifecycle & Retirement Criteria

Demonstrate the example with both an absent setting and an explicit SDD default. Pause after a delegated
experiment, resume in another session and finish with representative usage evidence. Verify a concurrent
SDD change still enforces its approvals, the next ordinary request follows SDD and the configuration
diff is empty. Exercise a conflicting SDD continuation and unreadable policy with no product writes.
Retain coverage for an adaptive-only installation.
