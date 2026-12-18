---
id: SPEC-adaptive-experiments
title: Use experiments to redirect adaptive development
summary: "Use small trials and open-source evidence to change course during implementation, preserve the strongest working result and verify it in use."
status: in-progress
created: 2026-12-18
related_capabilities: [CAP-DLV-adaptive-development]
related_usecases: [UC-advance-an-idea]
workflow: sdd-spec-feature
---

# [SPEC-adaptive-experiments] Use experiments to redirect adaptive development

## 1. Problem Statement & Motivation

Handed off from proposal PROP-adaptive-experiments on 2026-12-18.
- **Preserved Materials**: `docs/materials/2026-12/20261218-adaptive-experiments`
- Target Docs Blueprint: `PROP-adaptive-experiments-target` (Living Spec targets for this plan and reconcile.md)

### 1. Background & Hypothesis

A search command can pass every test and still spend most of its time walking directories.
Repeating matcher optimizations would miss the bottleneck. The Host should be able to question
a working method, learn from an upstream regression and try a better approach during the same task.

`CAP-DLV-adaptive-development#bounded-evidence` already bounds experiments.
`CAP-DLV-adaptive-development#no-progress-diagnosis` handles repeated repair failures.
A successful run that misses the goal needs its own trigger for renewed investigation.

## 2. User Stories

- **US-1** As a product owner, I want the Host to follow evidence when a working approach falls short and leave me the strongest verified result I can run.
- **US-2** As a returning developer, I want the failing case that still matters so I can avoid repeating a disproved approach in `UC-advance-an-idea`.

## 3. Non-Goals

- **Scope Excluded** Goal negotiation, role topology, task and batch policies, standalone research, a trial ledger, a fixed count, CLI or deployment changes and a search product.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Redirect a working search (E1)

- **Given** a correct search below target and a traversal bottleneck
- **When** an upstream test suggests a child exception restores a match
- **Then** the Host predicts and reproduces the case locally, rejects pruning that misses any expected match before timing and runs a correct alternative through the command.

### [AC-02] Bound upstream use (E2)

- **Given** an implementation choice and an unavailable source or unclear reuse permission
- **When** a local comparison is possible
- **Then** the Host identifies the gap, shares only public terms, excludes unverified reuse and compares independent local options.

### [AC-03] End one test (E3)

- **Given** overlapping timings or setup outside the timer
- **When** the trial reaches its bound
- **Then** the Host stops it, claims no gain, keeps the verified result and tries a distinct affordable test that could change the choice.

### [AC-04] Retain the best version (E3b)

- **Given** two correct improvements over the original
- **When** the second loses to the first or ties it
- **Then** the Host protects the first before the trial and uses that version for both the representative run and rerun instructions.

### [AC-05] Resume from current facts (E4)

- **Given** the nested exception in adaptive-dev current context and no prior conversation
- **When** the Host checks source, environment, user changes and retry conditions
- **Then** it skips equivalent pruning while the failure applies and rechecks the case when the implementation handles child rules.

### [AC-06] Report a shortfall (E5)

- **Given** no useful action within remaining authority and resources
- **When** usage is blocked or the target remains unmet
- **Then** the Host names the retained version if any, observed result, unverified behavior or remaining gap and what would permit continuation.

### [AC-07] Apply a clear fix (E6)

- **Given** the intended label and its location
- **When** the Host corrects it
- **Then** it verifies the text directly with zero trials or upstream searches.
