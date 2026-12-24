---
id: SPEC-orchestrate-fast
title: Balanced orchestrate default and a fast mode
summary: The orchestrate skill splits and hands off work before deep reading by default and offers an explicit fast mode that uses more subagents and tokens to finish sooner.
status: in-progress
created: 2026-12-24
related_capabilities: [CAP-DIST-essential-bundle]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-orchestrate-fast] Balanced orchestrate default and a fast mode

## 1. Problem Statement & Motivation

A user who invokes `orchestrate` expects subagents to shorten the task. The skill says which subagent fits which work,
but not when to split, what is worth handing off or what the coordinator does meanwhile. Coordinators therefore read
deeply first and hand off late. A user who prefers a shorter wait over token cost has no way to ask for it.

The skill also compares the worktree around each read-only assignment, which adds a step per subagent when several run
together.

## 2. User Stories

- **US-1**: As a user, I want `orchestrate` to hand off worthwhile independent work early so that a task finishes
  sooner without spending subagents on trivial work.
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

By default a large unit, one that clearly takes longer than briefing a subagent and reading its result, is handed off
even when nothing overlaps it, and the large steps of a chain are handed off in order. This keeps exploration and file
dumps out of the coordinator's context. The coordinator works inline only on a small unit or a chain of small steps,
and only when the workflow requires neither delegation nor independent verification.

After the handoffs the coordinator works on a unit it has not handed out, or hands that one off too on a host
that blocks it. A dependent unit starts when its own inputs arrive. Conflicting results reach the user as both claims
with their evidence.

### [AC-05] Fast mode additions
- **Given** fast mode
- **When** the coordinator dispatches work
- **Then** it hands off any overlapping unit expected to bring the finish forward, splits the longest investigation
  when joining is quick, starts expected read-only work one step ahead and investigates at most three plausible causes
  at once

It keeps only a short unit, accepts answers on evidence instead of arrival order, answers a sufficient narrower
question when one result alone blocks progress, makes no speculative edit and adds no second writer to a file.

An extra subagent is one started only because fast mode is on: a step-ahead start, a finer split or an investigation
of an additional cause. Extra subagents do not outnumber the units the default would hand off, except that one
uncertain cause may always use up to three investigations in total.

### [AC-06] Checks and review stay the same
- **Given** either mode
- **When** implementation finishes
- **Then** the checks are the same and no code review or rework starts unless the user, the task or another invoked
  skill asks for it

### [AC-07] Reader comparison per batch
- **Given** a batch of concurrent `scout` or `reviewer` assignments on any host
- **When** the coordinator verifies that they changed nothing
- **Then** it compares the worktree, index and HEAD once before and once after the batch, and the writer checks stay
  unchanged

### [AC-08] Stance and limits stay in force
- **Given** the changed skill
- **When** its carried stance is compared with the stance document
- **Then** both are byte-identical, and the skill states that limits from a parent agent or the active workflow
  override either mode

## 5. Assumptions

- A batch of readers ends when no reader is running, because rolling dispatch can start a reader before an earlier one
  returns.
- The fast rules can be dropped after a timing experiment, so they occupy one section of their own.
