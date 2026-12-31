---
id: PROP-context-refresh-reminder
title: Remind agents to refresh their context after compaction
summary: Offer an optional reminder to recover assigned work when a host reports compaction.
status: draft
created_at: 2026-12-31
target_area: host/
priority: medium
size: M
planning_effort: medium
dev_effort: medium
boundaries:
  owns:
    - host/
  excludes:
    - docs/direction/decisions/
task_kind: feature
workflow: sdd-proposal
depends_on: [PROP-agent-working-context]
---

# [PROP-context-refresh-reminder] Remind agents to refresh their context after compaction

**Purpose.** After compaction, an agent with assigned work gets a timely reminder to refresh its own
context. The reminder should work without exposing task notes or making recovery depend on hooks.

## 1. Background & Hypothesis

An agent can forget to invoke manual recovery. A host signal could prompt that step where delivery is reliable.
[Codex 0.180 hook dispatch](https://github.com/openai/codex/blob/rust-v0.180.0/codex-rs/core/src/hook_runtime.rs#L131-L160)
skips native children for `SessionStart` with source `compact`.
[Claude Code hook input](https://code.claude.com/docs/en/hooks#common-input-fields) can include child identity.
Live delivery after compaction remains unverified for both hosts.

## 2. Technical Spike Questions

- Which hosts deliver a post-compaction signal to the affected agent after manual and automatic compaction?
- Can each recipient establish that it has assigned context without reading another agent's notes?

## 3. Proposed Design & Impact

Assumed: Build on the manual refresh in `PROP-agent-working-context` and examine
`CAP-HOST-lifecycle-observation` for supported events. When enabled, send only a short reminder after
compaction. An agent with assigned context runs `devkit context refresh` for itself.
The reminder carries no task names, tags, IDs or notes. Delivery cannot change the selected context,
create a binding, advance an assignment revision or resume paused work.
If the signal is unavailable or its recipient is unclear, preserve manual recovery.

## Non-Goals

Exclude note injection, refresh on behalf of a child and changes to assignment ownership.

## 4. Lifecycle & Retirement Criteria

Exercise manual and automatic compaction separately for Host and child on each supported host.
Verify that ordinary startup and resume produce no reminder. Check disabled, missing and duplicate signals,
unassigned agents and concurrent siblings. With several contexts, verify that
duplicate reminders preserve selection and reveal no siblings. Confirm that manual recovery still works
with reminders disabled and after the selected context closes.
