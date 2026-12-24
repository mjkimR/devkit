---
id: SPEC-orchestrate-fast
title: Active delegation in orchestrate and a fast mode
summary: The orchestrate skill hands off all hands-on work by default, before deep reading, and offers an explicit fast mode that starts more subagents at once to finish sooner.
status: in-progress
created: 2026-12-24
related_capabilities: [CAP-DIST-essential-bundle]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-orchestrate-fast] Active delegation in orchestrate and a fast mode

## 1. Problem Statement & Motivation

A user who invokes `orchestrate` expects the coordinator to delegate actively. Up to v0.2.1 the skill had no exception
for inline work. A later change let the coordinator keep small work, with no recorded reason. The skill also does not
say when to split or what the coordinator does meanwhile. Coordinators therefore read deeply first, hand off late and
do hands-on work themselves. A user who prefers a shorter wait over token cost has no way to ask for it.

The skill also compares the worktree around each read-only assignment, which adds a step per subagent when several run
together.

## 2. User Stories

- **US-1**: As a user, I want `orchestrate` to hand off all hands-on work early so that independent parts run together
  and the coordinator's context stays free for the plan and decisions.
- **US-2**: As a user, I want to ask for a faster finish explicitly so that I accept more subagents and tokens only
  when time matters.
- **US-3**: As a user, I want the same checks and no unrequested review in either mode so that speed changes neither
  the scope nor the reliability of the result.

## 3. Non-Goals

1. **Scope Excluded**: Numbered levels, a thorough mode and any other mode.
2. **Scope Excluded**: Worktree fan-out that accepts merge conflicts, and concurrent writers on one file.
3. **Scope Excluded**: Changes to the stance document, the pattern files or the SDD and adaptive workflows that read
   them.
4. **Scope Excluded**: Any host setting for model speed, effort or subagent count.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Mode selection
- **Given** the arguments of an `orchestrate` invocation
- **When** they start with exactly `fast:` or consist only of `fast`
- **Then** fast mode applies to the text after `fast:`, or to the task already under discussion when no text follows
  `fast` or `fast:`

When a task is needed and none is under discussion, the coordinator asks for one and starts nothing.

The mode word is removed before the remaining text is read as the task. The skill states that the mode is unrelated to
any host model-speed setting.

### [AC-02] Ordinary task text keeps the default
- **Given** arguments that begin with the word "fast" but match neither form, such as `fast refresh is broken`
- **When** the skill selects a mode
- **Then** the default applies and every word is the task

### [AC-03] Description of the choice
- **Given** the skill's `description`
- **When** a user reads it in a skill listing
- **Then** it states how to select fast mode, that it finishes sooner by using more subagents and tokens, and that it
  runs the same checks and adds no review

### [AC-04] Dispatch in both modes
- **Given** a task with more than one unit, a unit being one question or change with its own finish condition
- **When** the coordinator starts it in either mode
- **Then** it makes at most three quick lookups, splits the task before deeper reading, states the mode, what is
  starting and anything a limit removed in one line, and sends all ready handoffs in one message up to the host limit

The coordinator hands off every unit of exploration, edits, tests and research, whatever its size, and each step of a
chain in order. In doubt it hands the unit off. The coordinator's own actions are only these:

- the plan, decisions, integration of results with the required worktree comparisons, and talking to the user
- the at most three quick lookups before the first dispatch
- a single trivial action whose brief would take longer than the action, unless the workflow requires delegation or
  independent verification

Several trivial actions in a row are handed off together as one unit. A `scout` receives one question.

While subagents run, the coordinator prepares the next handoffs and integrates arriving results, and starts no
hands-on unit of its own. A dependent unit starts when its own inputs arrive. Conflicting results reach the user as
both claims with their evidence.

### [AC-05] Fast mode additions
- **Given** fast mode
- **When** the coordinator dispatches work
- **Then** it follows the same hand-off rule and keeps the host's free subagent slots filled while distinct useful work
  remains

It splits large investigations and separable changes finer when joining the parts is quick, starts probably needed
read-only work one step ahead and drops it if its assumption fails, and investigates at most three plausible causes at
once. It accepts answers on evidence instead of arrival order.

Each subagent receives a distinct question or change, and an assignment repeats only for a selected pattern that needs
competing attempts. When one result alone blocks progress and a narrower answer is enough, the coordinator hands off
only the narrower question. No subagent makes a speculative edit, and no file gets a second writer.

### [AC-06] Checks and review stay the same
- **Given** either mode
- **When** implementation finishes
- **Then** the checks are the same and no code review or rework starts unless the user, the task or another invoked
  skill asks for it

A requested review or independent verification goes to a `reviewer` with the material, its revision and the criteria.
A failed required check gets one repair handoff with the failure output; this is unfinished work, not rework. When the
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
  override either mode

## 5. Assumptions

- A batch ends when none of its kind, readers or writers, is running, because rolling dispatch can
  start a subagent before an earlier one returns.
- The host limit and the rule against repeated assignments bound the number of subagents; no count cap is needed.
- The fast rules can be dropped after a timing experiment, so they occupy one section of their own.
