---
id: SPEC-with-lead-delegation
title: Leads on request
summary: When the user asks for leads, orchestrate and adaptive-dev run one lead per independent task at the same time, and each lead delegates the parts of its task one tier further.
status: in-progress
created: 2026-12-24
related_capabilities: [CAP-DIST-essential-bundle, CAP-DIST-agent-projections, CAP-DLV-adaptive-development, CAP-DLV-adaptive-kernel]
related_usecases: [UC-advance-an-idea, UC-extend-adaptive-development]
workflow: sdd-spec-feature
---

# [SPEC-with-lead-delegation] Leads on request

## 1. Problem Statement & Motivation

A user with several independent tasks can already run them together, but the main agent briefs and collects every
investigation, edit and check of each task itself. Its context fills with the inner steps of all of them.

- `orchestrate` lets a `role-worker` delegate further, but no text tells the coordinator when or how to use that.
- `adaptive-dev` forbids it: every role returns to the Host and never delegates.

## 2. User Stories

- **US-1**: As a user, I want to add `with lead` to `/orchestrate` or `/adaptive-dev` so that each independent task
  gets its own lead and all leads run at the same time.
- **US-2**: As a user, I want today's two-tier behavior when I do not ask for leads.
- **US-3**: As a user resuming an adaptive task later, I want my request for leads to still apply.

## 3. Non-Goals

1. **Scope Excluded**: A depth number, mode or argument syntax. `with lead` is an ordinary request in plain words.
2. **Scope Excluded**: More than three tiers. A lead starts no other lead.
3. **Scope Excluded**: Running adaptive trials with overlapping write scopes at the same time.
   **When to Reconsider**: when serial trials on the same files prove to be a bottleneck.
4. **Scope Excluded**: Leads in SDD workflows, which keep their own depth limit.
5. **Scope Excluded**: Host settings for subagent count or nesting.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] One concurrent lead per independent task
- **Given** a request for leads, as in `with lead`, and several independent tasks
- **When** the coordinator reads the orchestration stance
- **Then** it starts one lead for each task, all together up to the host's limit, and queues the rest
- **And** no lead receives several independent tasks

### [AC-02] Leads only on request
- **Given** no request for leads
- **When** the coordinator delegates under `orchestrate` or `adaptive-dev`
- **Then** it assigns every task directly, as before

### [AC-03] Three tiers at most
- **Given** a lead
- **When** it delegates
- **Then** its subagents never delegate, it starts no other lead, and it returns only to the agent that started it
- **And** a workflow that sets a lower delegation limit overrides the request
- **And** subagents that a lead runs together never share a file to modify

### [AC-04] Fallback
- **Given** a request for leads
- **When** a task has no parts to split, or the host cannot start a subagent from a subagent
- **Then** the coordinator says so in one line and assigns that work directly

### [AC-05] Attribution in orchestrate
- **Given** a lead whose subagents write files
- **When** the coordinator compares a batch
- **Then** it treats the lead and its subagents as one writer whose assigned paths are the lead's

### [AC-06] Adaptive lead role
- **Given** the `development` bundle
- **When** `devkit adaptive extensions show` runs
- **Then** it lists a sixth kernel role `lead` on `role-worker` after `clarifier`, with its role file
- **And** `lead` is the only kernel role whose file allows delegation

### [AC-07] Adaptive ownership
- **Given** an adaptive lead
- **When** the Host dispatches it
- **Then** a lead whose task writes has one worktree and one boundary record covering its subagents' writes
- **And** a lead whose task writes nothing gets neither and starts only read-only subagents
- **And** it runs its writing subagents one at a time and its read-only subagents together
- **And** the Host keeps current context, the task tier, the independent batch review and integration

### [AC-08] Adaptive resume
- **Given** an unfinished adaptive task whose user asked for leads
- **When** the Host checkpoints and resumes it
- **Then** the request is kept with the task and applies to later delegation

## Assumptions

- A request in other plain words, such as "give each task a lead", counts the same as `with lead`.
- Writing subagents of one adaptive lead run one at a time because concurrent adaptive writers need separate
  worktrees, and a lead owns one.
