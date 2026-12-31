---
id: PROP-context-selection
title: Manage multiple working contexts in one Host thread
summary: Let a Host group, inspect and close independent work without redirecting writes or losing decisions in SDD or Adaptive development.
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

# [PROP-context-selection] Manage multiple working contexts in one Host thread

**Purpose.** A Host can distinguish concurrent work after compaction and close finished work without losing
decisions that still apply. This should work for a short Adaptive investigation as well as a formal SDD Unit.

## 1. Background & Hypothesis

A Host reviews navigation while waiting for search measurements. Restoring all investigation notes obscures
the next decision. Restoring only the last investigation hides the outstanding review. Adaptive work can
start without a workspace and keep its task across retries (`.agents/skills/adaptive-dev/SKILL.md:30-54`).

## 2. Technical Spike Questions

- How can a bounded overview keep outstanding decisions discoverable across tasks?
- How should close handle a running assignment or interrupted cleanup without losing a finding?

## 3. Proposed Design & Impact

Extend `SPEC-agent-working-context` to several contexts per task. Give each a stable internal identity,
a name unique within its task and optional tags. In SDD, suggest a proposal, spec or Unit name. In
Adaptive, link an existing workspace when available. Name independent investigations under the original
task without requiring a workspace or a new task for each iteration.

- Open a context with `devkit context open search --tag research`. Group the Host's list by task.
  Tags filter the list, as in `devkit context list --tag research`. They confer no ownership.
- With several contexts, `devkit context refresh` shows outstanding decisions and next actions in a
  compact overview. Inspect one with `devkit context refresh search`. Inspection changes no write target.
  A delegate recovers only its verified assignment.
- Target a write explicitly with `devkit context checkpoint search`. Qualify names that collide across tasks.
  Omit the name only when the caller already has one verified target. If that binding disappears, show
  the remaining work and require an explicit choice before writing, even if only one candidate remains.
- On `devkit context close search`, retire its bindings and exclude it from default recovery. Keep applicable
  corrections and findings with their source, scope and evidence links in the parent. Allow cleanup once
  those facts are safe. A delayed write cannot recreate closed work or target a reused name.

## Non-Goals

Exclude a persistent selection set by `use`, renaming and a separate pause/resume lifecycle. Closing notes
leaves workflow status, the parent task, other assignments and project handoff records unchanged.

## 4. Lifecycle & Retirement Criteria

Exercise SDD and Adaptive with and without an Adaptive workspace. Open navigation and search, tag both
and inspect search. Confirm an explicit navigation checkpoint still reaches navigation. Compact and
recover both pending actions. Close search and deliver delayed Host and child writes. Verify that
navigation stays unchanged when it becomes the only remaining context and when the name search is reused.
Repeat with duplicate names across tasks. Interrupt cleanup and verify that the parent retains the
finding and enough evidence to reassess it without loading the investigation history.
