---
id: SPEC-orchestrate-fast
title: Active delegation in orchestrate
summary: The orchestrate skill hands off all hands-on work before deep reading, keeps steps that need no coordinator decision in one unit and has no modes.
status: in-progress
created: 2026-12-24
related_capabilities: [CAP-DIST-essential-bundle]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-orchestrate-fast] Active delegation in orchestrate

## 1. Problem Statement & Motivation

A user who invokes `orchestrate` expects the coordinator to delegate actively. Up to v0.2.1 the skill had no exception
for inline work. A later change let the coordinator keep small work, with no recorded reason. The skill also does not
say when to split or what the coordinator does meanwhile. Coordinators therefore read deeply first, hand off late and
do hands-on work themselves.

Splitting too finely also costs time. When the coordinator hands an investigation, its fix and the check to different
subagents in turn, it re-examines the result between the steps.

The skill also compares the worktree around each read-only assignment, which adds a step per subagent when several run
together.

## 2. User Stories

- **US-1**: As a user, I want `orchestrate` to hand off all hands-on work early so that independent parts run together
  and the coordinator's context stays free for the plan and decisions.
- **US-2**: As a user, I want one subagent to carry steps that need no decision between them so that handoffs do not
  slow the task down.
- **US-3**: As a user, I want to ask for broader delegation in plain words so that I need no mode or syntax.
- **US-4**: As a user, I want no unrequested review so that active delegation does not widen the scope of my task.

## 3. Non-Goals

1. **Scope Excluded**: Modes, levels and any mode syntax in the arguments.
2. **Scope Excluded**: Worktree fan-out that accepts merge conflicts, and concurrent writers on one file.
3. **Scope Excluded**: Changes to the stance document, the pattern files or the SDD and adaptive workflows that read
   them.
4. **Scope Excluded**: Any host setting for model speed, effort or subagent count.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Task selection
- **Given** an `orchestrate` invocation
- **When** its arguments contain text
- **Then** every word is the task

Without arguments the task under discussion applies. When there is none, the coordinator asks for a task and starts
nothing.

### [AC-02] Unit size
- **Given** dependent steps that need no decision of the coordinator between them, such as finding a cause, fixing it and running
  its check
- **When** the coordinator splits the task
- **Then** one subagent receives them as one unit, not a `scout` followed by an `implementer`

For a defect that needs fixing and has an unknown cause, one `implementer` receives the investigation, the fix and its check, with a read
scope wide enough to find the cause and a write scope. A `scout` receives a question whose answer the coordinator needs
to decide, split work or answer the user. The remaining steps of a chain are handed off in order.

### [AC-03] Plain description
- **Given** the skill's `description`
- **When** a user reads it in a skill listing
- **Then** it states what the skill does and that only an explicit invocation starts it, and describes no argument syntax

### [AC-04] Dispatch
- **Given** a task with more than one unit, a unit being one question or change with its own finish condition
- **When** the coordinator starts it
- **Then** it makes at most three quick lookups, splits the task before deeper reading, states what is starting and
  anything a limit removed in one line, and sends all ready handoffs in one message up to the host limit

The coordinator hands off every unit of exploration, edits, tests and research, whatever its size. In doubt
it hands the unit off. The coordinator's own actions are only these:

- the plan, decisions, integration of results with the required worktree comparisons, and talking to the user
- the at most three quick lookups before the first dispatch
- a single trivial action whose brief would take longer than the action, unless the workflow requires delegation or
  independent verification

Several trivial actions in a row are handed off together as one unit. A `scout` receives one question.

While subagents run, the coordinator prepares the next handoffs and integrates arriving results, and starts no
hands-on unit of its own. A dependent unit starts when its own inputs arrive. Conflicting results reach the user as
both claims with their evidence.

### [AC-05] Broader delegation on request
- **Given** a user who asks for more active or broader delegation
- **When** the coordinator dispatches work
- **Then** it splits independent work finer and starts more subagents up to the host's limit, each with a distinct
  assignment unless a selected pattern needs competing attempts

### [AC-06] Repair and review
- **Given** an orchestrated task
- **When** implementation finishes
- **Then** no code review or rework starts unless the user, the task or another invoked skill asks for it

A requested review or independent verification goes to a `reviewer` with the material, its revision and the criteria.
A failed required check of a change gets one repair handoff with the failure output; this is unfinished work, not rework. When the
check fails again, the unit stops and is reported.

### [AC-07] Comparison per batch
- **Given** a batch of concurrent `scout` or `reviewer` assignments on any host, or a batch of concurrent writers in
  which one writer's subagent definition does not state `Host projection: native.`
- **When** the coordinator verifies what the batch changed
- **Then** it compares the worktree, index and HEAD once before and once after the batch, and checks a writer batch
  against the combined reported paths and assigned scopes

The record before a writer batch is taken before its first such writer starts, even if other writers are already
running.

### [AC-08] Stance and limits stay in force
- **Given** the changed skill
- **When** its carried stance is compared with the stance document
- **Then** both are byte-identical, and the skill states that limits from a parent agent or the active workflow
  override its dispatch steps

## 5. Assumptions

- A batch ends when none of its kind, readers or writers, is running, because rolling dispatch can
  start a subagent before an earlier one returns.
- The host limit and the rule that assignments are distinct bound the number of subagents; no count cap is needed.
- A user who finds the delegation too slow asks for more in plain words, so no argument syntax is needed.
