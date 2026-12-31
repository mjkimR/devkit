---
id: PROP-context-selection
title: Manage multiple working contexts in one Host thread
summary: Let a Host switch, group and close independent work without losing ongoing decisions in SDD or Adaptive development.
status: draft
created_at: 2026-12-31
target_area: distribution/
priority: high
size: L
planning_effort: high
dev_effort: high
boundaries:
  owns:
    - distribution/
    - delivery/
  excludes:
    - docs/direction/decisions/
task_kind: feature
workflow: sdd-proposal
depends_on: [PROP-agent-working-context]
---

# [PROP-context-selection] Manage multiple working contexts in one Host thread

**Purpose.** A Host can distinguish concurrent work after compaction and close finished work without losing
decisions that still apply. This should work for a short Adaptive investigation as well as a formal SDD Unit.

## 1. Background & Hypothesis

A Host reviews navigation while waiting for search measurements. Restoring all investigation notes obscures
the next decision. Restoring only the last investigation hides the outstanding review. Adaptive work can
start without a workspace and keep its task across retries (`.agents/skills/adaptive-dev/SKILL.md:30-54`).

## 2. Technical Spike Questions

- How can a Host discover outstanding work after losing its selection while keeping large lists bounded?
- How should close handle running assignments and preserve findings if cleanup is interrupted?

## 3. Proposed Design & Impact

Extend `PROP-agent-working-context` to several contexts per task. Each has a stable internal identity,
a name unique within its task and optional reusable tags. Renaming or retagging preserves bindings.
A tag filters a list and never selects a write target.

- In SDD, suggest names from a proposal, spec or Unit. In Adaptive, link an existing workspace when available.
  The Host can name an investigation under the original task without creating a workspace or a new task per
  iteration. Split when work can finish, pause or be delegated independently.
- Let the Host use `devkit context open search --tag research`, `list --tag research` and `use search`.
  Keep selection local to the Host and project. Group concurrent tasks by task identity. Require a qualified
  choice when names collide across tasks. Never infer ownership from a name, tag or latest write.
- With one active context, restore it directly. With several, `refresh` shows a compact overview of outstanding
  work and details only for the current selection. Without a selection show the overview and require a choice
  before writing. Named `refresh search` inspects without switching. Delegates see only their own assignment.
- Pause retains a summary and allows explicit resume. On close, retain relevant conclusions and evidence links
  for the Host, preserve applicable corrections and retire bindings. Exclude closed work from default recovery.
  Allow later cleanup of closed transient data without deleting live references or authoritative records.

## Non-Goals

Context transitions do not complete a spec, retire a task, resume a paused workspace or replace
`.devkit/adaptive-dev.md`. No mandatory workspace or fixed iteration schedule.

## 4. Lifecycle & Retirement Criteria

Exercise SDD and Adaptive, including Adaptive without a workspace. Open navigation and search, tag both,
inspect search while navigation is selected and verify the next checkpoint still targets navigation.
Compact with and without a selection. Pause and resume one context, close it with a finding and clean it up.
Confirm the finding remains available without the investigation history. Repeat with duplicate names across
tasks, a renamed context, a late child write and a reused name. Check unrelated assignments remain unchanged.
