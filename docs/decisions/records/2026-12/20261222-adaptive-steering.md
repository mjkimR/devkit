---
id: ADR-adaptive-steering
title: Keep steering with the active adaptive Host
summary: "For mid-task suggestions and explicit requests to finish, we let the active Host apply steering to the current task, to keep independent work moving, accepting that the Host must judge which work is essential."
status: accepted
created_at: 2026-12-22
proposal: SPEC-adaptive-steering
---

# [ADR-adaptive-steering] Keep steering with the active adaptive Host

Superseded in part by `ADR-adaptive-host-discretion`: the clause "Independent comparison stays in force" only.

## 1. Context & Problem Statement

A suggestion can open a fresh experiment while useful work is running. A user who wants
a partial result needs a way to end exploration while preserving checks and unfinished work.

## 2. Decision Drivers

- Keep one owner of the next action.
- Protect active writers and verification time.
- Keep controls explicit across sessions.

## 3. Considered Options

- Inferring mode from phrases makes speculative discussion ambiguous.
- An explicit skill on the existing Host (selected) reuses task evidence and checkpoints.
- A separate CLI could check syntax but would need live task evidence to decide applicability.

## 4. Decision Outcome

- Only the active adaptive Host applies steering. → `CAP-DLV-adaptive-development#steering-scope` (MUST).
- The user can narrow remaining work to finishing. → `CAP-DLV-adaptive-development#convergence` (MUST).
- Independent comparison stays in force.

## 5. Consequences

The Host still judges which repair is essential. Revisit tooling if a reproducible loss of
task state requires a machine check beyond the existing context checks.

## 6. Confirmation

Review the interrupted trial, resumed task and partial result in `SPEC-adaptive-steering`.
