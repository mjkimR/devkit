---
id: SPEC-retro
title: Review tool and skill use with a global retro
summary: Offer an explicit, context-first retrospective on the last task from any repository. Rank evidenced improvements by impact and recommend leaving things alone when changes would add little value.
status: planned
created: 2026-12-14
related_capabilities: [CAP-DIST-essential-bundle, CAP-DIST-global-scope]
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-retro] Review tool and skill use with a global retro

## 1. Problem Statement & Motivation

Handed off from proposal PROP-retro on 2026-12-14.

### 1. Background & Hypothesis

A developer who has just used a skill or tool should be able to ask whether changing it would have helped
without composing a review prompt. The session audit in CAP-DLV-pilot-debrief includes diff inspection,
dispositions and a decision request (bundles/devkit-catalog/src/devkit_catalog/pilot_debrief/bundle/skills/pilot-debrief/SKILL.md:30-60).
An everyday retrospective can often answer from the task already in view.

## 2. User Stories

- **US-1**: As a developer, I want one global command to assess the tools I just used without preparing a prompt.
- **US-2**: As a maintainer, I want to focus on one skill and skip changes whose cost exceeds their benefit.

## 3. Non-Goals

1. **Scope Excluded**: Automatic edits, feedback filing, transcript access, persistent observation, external
   research, delegation, token benchmarks and changes to existing pilot installations.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Opt-in access
- **Given** a user-global installation of the essential skills preset
- **When** a developer opens a plain workspace
- **Then** retro is available for explicit invocation without a project prerequisite or automatic trigger.

### [AC-02] Scope and evidence
- **Given** a conversation with multiple tasks
- **When** the developer invokes retro with no argument or a named tool, skill or free-form focus
- **Then** the response covers only the latest task or requested focus, citing observed use and separating inference.
  Start with a focus keeps observations in conversation until the next review. Neither path writes files.

### [AC-03] Proportionate recommendations
- **Given** an observed wrong result and repeated avoidable work with a small fix
- **When** the developer reviews the task
- **Then** the response presents the defect as P1 before the improvement as P2 with evidence and a minimal action.
  A speculative generalization produces no suggestion.

### [AC-04] Stop early
- **Given** only a minor inconvenience, no worthwhile findings or missing evidence
- **When** the developer invokes retro
- **Then** the response respectively recommends no change with a P3 note, reports no change, or states the
  evidence gap. It asks no follow-up question and performs no remediation.
