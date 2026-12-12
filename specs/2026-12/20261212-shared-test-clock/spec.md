---
id: SPEC-shared-test-clock
title: Shared test infrastructure for deterministic deadline tests
summary: Introduce a shared, development-only fake clock so Python tests can verify deadline boundaries across packages without sleeping.
status: planned
created: 2026-12-12
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-shared-test-clock] Shared test infrastructure for deterministic deadline tests

## 1. Problem Statement & Motivation

Handed off from proposal PROP-shared-test-clock on 2026-12-12.
- **Preserved Materials**: `docs/materials/2026-12/20261212-shared-test-clock`
- Target Docs Blueprint: `PROP-shared-test-clock-target` (Living Spec targets for this plan and reconcile.md)

### 1. Background & Hypothesis

Two tests need control over the same deadline calculation.

- `Deadline` reads `time.monotonic()` at creation and on each remaining-time check.
  It expires when the remaining time reaches zero (`libs/devkit-core/src/devkit_core/core/deadline.py:32-52`).
  The core test checks that successive readings do not increase, then uses a separate zero-second deadline
  for expiry (`libs/devkit-core/tests/integration/core/test_deadline.py:21-42`).
- Scope collection reserves time for finalization after computation
  (`packages/devkit-spec/src/devkit_spec/features/scope/services/collection.py:60-67`).
  Its test forces computation to expire by setting `self.compute._end = 0` after reading sources
  (`packages/devkit-spec/tests/integration/features/scope/test_collection.py:259-286`).
  That ties the test to how the deadline stores its end time.

A shared `FakeClock` would let both tests advance through expiry on demand. The expected benefit is repeatable
coverage of the exact boundary and a scope test independent of the deadline's private state. Neither case
establishes a suite-wide speedup or a measured rate of intermittent failures.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Shared test infrastructure for deterministic deadline tests so that system capabilities are extended.

## 3. Non-Goals

1. **Scope Excluded**: <what this change will not do>

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] <scenario>
- **Given** <precondition>
- **When** <action>
- **Then** <expected result>

## 5. Carried Proposal Notes

Sections of the proposal that did not map to a spec section. Trim or promote them while drafting; they are not contracts.

### 2. Technical Spike Questions

Planning settled the three questions below. The source checks in `MAT-shared-test-clock`
explain the import and test selection paths. `ADR-shared-test-clock` compares the options.

- **Where does the utility live?** Use one module, `tools/devkit-dev/src/devkit_dev/testing.py`.
  Add `testing` to the development tool's `root_modules`. Keep all product dependency lists unchanged.
  Both tests import `FakeClock` directly. Add the tool's source to package-local test search paths and
  any package-local type checker paths that need it.
- **What reads the clock?** Add a protected instance method `Deadline._now()` returning
  `time.monotonic()`. Use it for construction and `remaining()`. A test subclass overrides only
  that method to read its own clock. The inherited constructor still computes the end, and the
  inherited checks still select the original error factory. Keep the public signature unchanged.
- **How does collection expire?** Use a test subclass of the scope `Deadline` only while the
  original `Collector.__init__` builds the total and computation budgets. Wrap that initializer
  in the test and bind `collection.Deadline` inside `monkeypatch.context()` for the call alone.
  Exit the context before `execute()` to keep the existing use case and give every source a
  real deadline. After the original `read_sources` returns, advance the clock by
  `self.compute.remaining()`. Assert that computation has expired and the total deadline
  still has time. The collector owns the budget calculation.

### 3. Proposed Design & Impact

#### Shared utility ownership

Use `devkit_dev.testing` as the preferred home for concrete utilities with consumers in multiple packages,
as allowed by `ARCH-05-2-components`. Start with one utility, `FakeClock`. The workspace includes `devkit-dev`
in its development group and exposes its source to pytest (`pyproject.toml:58-69`, `pyproject.toml:108-119`).
The structure configuration lists only `source_index` as a root module for `devkit_dev`
(`.devkit/architecture.toml:174-179`). Keep this declaration in the existing schema.

Keep package-specific helpers in the owning package's `tests/support/`. Register fixtures in the narrowest
`conftest.py` that needs them. Document how to run each consumer from its package root in the CI/CD guide.
Preserve the existing examples of cross-package reuse.

| Helper | Current consumer |
| --- | --- |
| `coresupport.git` | Docs imports Git isolation fixtures in `packages/devkit-docs/tests/conftest.py:6-7`. |
| `distsupport.bundle_text` | Spec reuses bundle readers in `packages/devkit-spec/tests/support/spec_support/bundle_text.py:15`. |
| `docs_support.formal_lifecycle` | Spec runs lifecycle scenarios in `packages/devkit-spec/tests/e2e/bundles/spec/test_sdd_baseline_scenarios.py:15`. |

#### Clock behavior

Create a fresh `FakeClock()` at zero for each test. Its `monotonic()` returns seconds without advancing.
`advance(seconds)` moves forward by the specified amount. Zero leaves the reading unchanged.
Reject a negative or non-finite advance with `ValueError` and keep the old reading. Keep the helper
independent of pytest, product classes, wall time and process-wide patches.

#### Verification

1. **Clock isolation.** Create two clocks in one test. Advance one and show that repeated readings of the
   other stay fixed. Keep the process-wide clock untouched. Product code uses the real monotonic clock by default.
2. **Core deadline.** Start a five-second deadline at zero. Advance to 4.5, 5 and 5.5 seconds with no real
   sleep. Assert remaining times of 0.5, 0 and −0.5 seconds on the same deadline. Check that only the first
   reading passes `check()`. Verify the default and caller-supplied errors preserve the step and original budget.
3. **Scope collection.** Replace the private field write with an advance to the computation cutoff. With
   at least one candidate pair, verify zero comparisons, incomplete coverage and a `comparisons` problem with
   reason `source-timeout`. Keep the real Git worktree setup. Before reading sources, assert
   that both collector budgets use the test subclass and that `source_deadline()` returns
   the original scope deadline type. Check that no finalization timeout is reported.
4. **Integration and packaging.** Run the two consumers together and separately from their package roots.
   Verify that a change limited to `testing.py` selects both tests, allowing the normal full fallback.
   Verify that production imports succeed without `devkit-dev`. Retain the real process timeout and lock
   contention tests (`libs/devkit-core/tests/integration/core/test_deadline.py:94-98`,
   `libs/devkit-core/tests/integration/core/test_locks.py:44-88`). Run lint, type checks and `just test-affected`.

#### Non-goals

Exclude a new distribution, public API expansion, runtime dependencies, bulk helper migration, frontend
changes and simulation of external workers. This proposal sets no suite runtime target.

### 4. Lifecycle & Retirement Criteria

Hand off the helper, its two uses and the ownership guidance together so the first delivery demonstrates reuse. If either consumer
requires global time changes or a runtime dependency, revisit the design before handoff.

To roll back, restore the two tests and their original time sources together, then remove the unused helper and
its configuration and documentation changes. Existing package helpers keep their import paths.

