---
id: SPEC-shared-test-clock
title: Shared test infrastructure for deterministic deadline tests
summary: "Share a development-only clock across Python tests to exercise exact deadline boundaries while Git operations retain real timeouts."
status: in-progress
created: 2026-12-12
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-shared-test-clock] Shared test infrastructure for deterministic deadline tests

## 1. Problem Statement & Motivation

Elapsed real time makes an exact countdown boundary hard to observe. The scope collector test forces
expiry by assigning to a deadline's private end time. Both tests can advance a local clock while
exercising the same calculation that production uses. See `MAT-shared-test-clock` and `ADR-shared-test-clock`.

## 2. User Stories

- **US-1** Contributors can reproduce each side of expiry and the exact cutoff without sleeping.
- **US-2** Scope maintainers can exhaust computation while preserving the finalization reserve and real Git timeouts.
- **US-3** Package authors can reuse the clock from the workspace or a package without a product dependency.

## 3. Non-Goals

**Scope Excluded** includes a new distribution, bulk fixture migration, public API changes, global time
patches, simulated external processes, viewer changes and a suite runtime target.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Clocks are independent

- **Given** two fresh `FakeClock` instances at zero
- **When** one advances by 4.5 seconds and then zero
- **Then** repeated readings remain 4.5 and 0 respectively, with the process clock untouched.

### [AC-02] Invalid increments preserve state

- **Given** a clock with a positive reading
- **When** a test advances it by a negative value, infinity of either sign or NaN
- **Then** each call raises `ValueError` and leaves the reading unchanged.

### [AC-03] Exact expiry preserves the original error context

- **Given** a five-second core deadline starting at zero
- **When** its clock reaches 4.5, 5 and 5.5 seconds without sleeping
- **Then** the same deadline has 0.5, 0 and −0.5 seconds left and only the first check succeeds.
  Both error paths preserve the step and five-second budget. The default error code remains `DEADLINE_EXCEEDED`.

### [AC-04] Scope skips comparisons while retaining time to finalize

- **Given** a real Git worktree with at least one comparison candidate and only the two collector budgets on a test clock
- **When** the clock advances by the remaining computation budget after sources are read
- **Then** computation expires with positive total time remaining. No comparison runs, no pair is returned and
  incomplete coverage records `comparisons` with `source-timeout` and no finalization problem.

### [AC-05] External waits stay bounded

- **Given** the original scope deadline class is restored before source reads
- **When** a source deadline is created or a Git process stalls with an open output pipe
- **Then** the deadline uses the original class and the real timeout tests terminate the stalled process group.

### [AC-06] Consumers share a development tool

- **Given** direct test imports of `devkit_dev.testing.FakeClock` in core and spec
- **When** both consumers run from their package roots and the workspace, and only the helper is passed to test selection
- **Then** all runs pass and the selection covers both consumers. Product deadline modules import without `devkit_dev`.
