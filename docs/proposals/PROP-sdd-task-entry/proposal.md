---
id: PROP-sdd-task-entry
title: Run an explicit SDD task in an Adaptive project
summary: "Let /spec start one SDD task under an adaptive-dev project default. Apply its lifecycle checks and approvals without changing how unrelated work runs."
status: reviewing
created_at: 2026-12-18
target_area: capabilities/delivery/
priority: high
size: L
planning_effort: high
dev_effort: high
milestone: MS-adaptive-development-overhaul
depends_on: [SPEC-task-approach-policy]
boundaries:
  owns:
    - packages/devkit-spec/
    - docs/capabilities/delivery/CAP-DLV-project-policy.md
    - docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
    - docs/usecases/delivery/UC-route-development-intent.md
    - docs/development/reference/spec.md
  excludes:
    - packages/devkit-adaptive/
    - packages/devkit-dist/
task_kind: feature
workflow: sdd-proposal
---

# [PROP-sdd-task-entry] Run an explicit SDD task in an Adaptive project

## 1. Background & Hypothesis

A team exploring ideas with adaptive development may want SDD for one public API change. The SDD
router checks project policy before entry (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/SKILL.md.jinja:12`).
The mutation guard reads the project approach from the root
(`packages/devkit-spec/src/devkit_spec/features/policy/services/lifecycle.py:14`).
Changing only the router would leave the first record creation blocked.

Use the task choice from `SPEC-task-approach-policy` consistently from intake through completion.
This should give the team SDD for the API change while keeping its next ordinary request adaptive.

## 2. Technical Spike Questions

- How can the Host establish the task choice before the first Unit exists and recover it through
  Planning, handoff, worker worktrees and resumption, including a session with no Unit?
- Which spec assets, policies and integration providers does each operation actually need? How should
  missing prerequisites be reported before that operation changes files or branches?

## 3. Proposed Design & Impact

- Accept explicit `/spec` for new work under either default. Apply ordinary SDD classification,
  project and document checks, workflow verification and the approvals required at that depth.
  Selecting SDD grants no approval. Keep the choice through follow-ups and delegated work.
- Have `devkit spec policy`, the router, resume guidance and direct and composed lifecycle commands
  consume the same task selection. Refuse a conflicting or unbound mutation under an adaptive default
  before side effects. Keep inspection and the checks on existing SDD records available.
- Explain missing prerequisites and the action needed to supply them. Leave configuration, asset
  selection and the project default untouched. Adaptive-only projects can continue without devkit-spec.
- Reserve `sdd-baseline` for deliberate project adoption
  (`docs/capabilities/delivery/CAP-DLV-sdd-baseline-adoption.md:39`).
  Exclude switching an ongoing task, converting adaptive history or changing the shared resolver.

## 4. Lifecycle & Retirement Criteria

Verify a session and a proposal through handoff and resumed Development under an adaptive default.
Compare their checks and approval outcomes with equivalent SDD-default tasks. Exercise a concurrent
adaptive task and the next ordinary request, neither of which should acquire SDD records. Verify that
missing prerequisites, an unbound write and an attempt to switch a live task leave no partial effects.
Retain the existing default and history throughout.
