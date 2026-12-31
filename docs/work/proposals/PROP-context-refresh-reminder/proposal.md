---
id: PROP-context-refresh-reminder
title: Remind agents to refresh their context after compaction
summary: Offer an optional reminder to recover assigned work when a host reports compaction.
status: reviewing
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
depends_on: [SPEC-agent-working-context]
---

# [PROP-context-refresh-reminder] Remind agents to refresh their context after compaction

**Purpose.** After compaction, an agent with assigned work gets a timely reminder to refresh its own
context. The reminder should work without exposing task notes or making recovery depend on hooks.

## 1. Background & Hypothesis

An agent can forget to invoke manual recovery. A host signal could prompt that step where delivery is reliable.
[Codex 0.180 hook dispatch](https://github.com/openai/codex/blob/rust-v0.180.0/codex-rs/core/src/hook_runtime.rs#L144-L169)
skips native children for `SessionStart` with source `compact`. The devkit adapter covers local Codex
CLI hooks on POSIX (`docs/behavior/capabilities/host/CAP-HOST-lifecycle-observation.md:33-36,59-63`).
[Claude Code SessionStart](https://code.claude.com/docs/en/hooks#sessionstart) documents a compact event.
Its [root instructions](https://code.claude.com/docs/en/memory#instructions-seem-lost-after-compact)
offer another way to surface recovery guidance. Verify live delivery separately for each role and host.

## 2. Technical Spike Questions

- Which hosts deliver a post-compaction signal to the affected agent after manual and automatic compaction?
- Can each recipient establish that it has assigned context without reading another agent's notes?

## 3. Proposed Design & Impact

Build on manual refresh in `SPEC-agent-working-context`. Use `CAP-HOST-lifecycle-observation` to
identify supported events. When enabled, a compaction hook sends a short reminder to run
`devkit context refresh` if assigned work exists. Each recipient resolves its own assignment.
The reminder carries no task names, tags, IDs or notes. Repeated reminders leave bindings, work
targets and progress unchanged.

Make the manual step discoverable through development guidance independently of hook delivery.
Identify unsupported or unverified host and role combinations there. A configured Host hook alone
cannot establish delivery to a child. When delivery is uncertain, rely on manual recovery.

## Non-Goals

Exclude note injection, checkpoint writes, refresh on behalf of a child and changes to assignment ownership.

## 4. Lifecycle & Retirement Criteria

Exercise manual and automatic compaction separately for Host and child on each supported host.
Verify that ordinary startup and resume produce no reminder. Check disabled, missing and duplicate signals,
unassigned agents and concurrent siblings. With a configured Host hook and no child signal, verify that
the child discovers the limitation and refreshes unaided before acting. Record observed delivery by role.

A single assignment suffices for these checks. Once named contexts and reminders are both available,
also check that duplicate reminders leave write targets unchanged and that a closed context stays closed.
