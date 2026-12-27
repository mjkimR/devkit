---
id: SPEC-moonshot-exploration
title: Take Moonshot designs through experiments
summary: Protect high-risk exploration and turn independent designs into comparable candidates using bounded experiments and honest evaluation.
status: in-progress
created: 2026-12-27
related_capabilities: [CAP-DIST-essential-bundle, CAP-DIST-agent-projections]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-moonshot-exploration] Take Moonshot designs through experiments

## 1. Problem Statement & Motivation

A radical design can lose its chance to compete when its execution stops at the first assumption test.
Users need room to turn the idea into a verifiable alternative, including on subjective problems.

## 2. User Stories

- **US-1** As a user, I want a difficult goal to drive experimentation even after a conventional attempt succeeds.
- **US-2** As a coordinator, I want evidence I can independently check and reuse after a failed experiment.

## 3. Non-Goals

- **Scope Excluded** No new host permission, independent designer file access, implicit competition,
  extra mandatory worker, larger default cap or mandatory approval before the first round.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Challenge the method
- **Given** a concrete problem with binding constraints
- **When** briefing a designer
- **Then** set a seemingly unreachable outcome, expect misses and protect reasoning and resources despite low odds.
  Retain the designer's independent context.

### [AC-02] Explore beyond the probe
- **Given** an independent design and a protected experiment
- **When** the approach remains viable
- **Then** the same experiment assignment builds, measures and revises a comparable candidate in isolation,
  or works through concrete cases and counterexamples in read-only mode. A conventional success cannot cancel it.

### [AC-03] Score and close
- **Given** an evaluation and competing attempts
- **When** selecting results
- **Then** audit the evaluation before locking it, compare complete candidates independently and distinguish partial evidence.
  Stop unproductive variants, retain verified discoveries before cleanup and expose bounded next choices for useful unfinished work.
