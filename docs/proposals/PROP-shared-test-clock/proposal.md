---
id: PROP-shared-test-clock
title: Shared test infrastructure for deterministic deadline tests
summary: "Introduce a shared, development-only fake clock so Python tests can verify deadline boundaries across packages without sleeping."
status: reviewing
created_at: 2026-12-12
target_area: libs/devkit-core/
priority: medium
size: M
planning_effort: medium
dev_effort: medium
boundaries:
  owns:
    - tools/devkit-dev/src/devkit_dev/
    - tools/devkit-dev/tests/
    - .devkit/architecture.toml
    - libs/devkit-core/src/devkit_core/core/deadline.py
    - libs/devkit-core/tests/unit/core/
    - libs/devkit-core/tests/integration/core/test_deadline.py
    - libs/devkit-core/tests/support/coresupport/
    - libs/devkit-core/pyproject.toml
    - packages/devkit-spec/src/devkit_spec/features/scope/
    - packages/devkit-spec/tests/integration/features/scope/test_collection.py
    - packages/devkit-spec/pyproject.toml
    - docs/architecture/ARCH-05-2-components.md
    - docs/development/ci-cd.md
  excludes:
    - docs/decisions/
    - extensions/devkit-viewer/frontend/
    - libs/devkit-core/tests/integration/core/test_locks.py
task_kind: feature
workflow: sdd-proposal
---

# [PROP-shared-test-clock] Shared test infrastructure for deterministic deadline tests

## 1. Background & Hypothesis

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

## 2. Technical Spike Questions

- **Q1.** Can both packages import `devkit_dev.testing` from the workspace and their own test configurations
  without adding a runtime dependency? Compare the changes required by `coresupport`. Check how a change to
  the shared helper selects both consumers in `just test-affected`.
- **Q2.** What is the smallest way to supply the same monotonic reading at construction and on subsequent
  checks? Keep the public `Deadline` signature and the scope subclass's error factory intact
  (`packages/devkit-spec/src/devkit_spec/features/scope/models/deadline.py:18-26`).
- **Q3.** How can the collection test advance to the computation cutoff after reading real sources while
  the total deadline still allows finalization? Verify that the clock affects only the intended deadlines.

## 3. Proposed Design & Impact

### Shared utility ownership

Use `devkit_dev.testing` as the preferred home for concrete utilities with consumers in multiple packages,
as allowed by `ARCH-05-2-components`. Start with one utility, `FakeClock`. The workspace includes `devkit-dev`
in its development group and exposes its source to pytest (`pyproject.toml:58-69`, `pyproject.toml:108-119`).
The structure configuration lists only `source_index` as a root module for `devkit_dev`
(`.devkit/architecture.toml:174-179`). Declare the chosen utility there if it lives under `devkit_dev`.

Keep package-specific helpers in the owning package's `tests/support/`. Register fixtures in the narrowest
`conftest.py` that needs them. Document how to run each consumer from its package root in the CI/CD guide.
Preserve the existing examples of cross-package reuse.

| Helper | Current consumer |
| --- | --- |
| `coresupport.git` | Docs imports Git isolation fixtures in `packages/devkit-docs/tests/conftest.py:6-7`. |
| `distsupport.bundle_text` | Spec reuses bundle readers in `packages/devkit-spec/tests/support/spec_support/bundle_text.py:15`. |
| `docs_support.formal_lifecycle` | Spec runs lifecycle scenarios in `packages/devkit-spec/tests/e2e/bundles/spec/test_sdd_baseline_scenarios.py:15`. |

### Verification

1. **Clock isolation.** Create two clocks in one test. Advance one and show that repeated readings of the
   other stay fixed. Keep the process-wide clock untouched. Product code uses the real monotonic clock by default.
2. **Core deadline.** Start a five-second deadline at zero. Advance to 4.5, 5 and 5.5 seconds with no real
   sleep. Assert remaining times of 0.5, 0 and −0.5 seconds on the same deadline. Check that only the first
   reading passes `check()`. Verify the default and caller-supplied errors preserve the step and original budget.
3. **Scope collection.** Replace the private field write with an advance to the computation cutoff. With
   at least one candidate pair, verify zero comparisons, incomplete coverage and a `comparisons` problem with
   reason `source-timeout`. Keep the real Git worktree setup.
4. **Integration and packaging.** Run the two consumers together and separately from their package roots.
   Verify that production imports succeed without `devkit-dev`. Retain the real process timeout and lock
   contention tests (`libs/devkit-core/tests/integration/core/test_deadline.py:94-98`,
   `libs/devkit-core/tests/integration/core/test_locks.py:44-88`). Run lint, type checks and `just test-affected`.

### Non-goals

Exclude a new distribution, public API expansion, runtime dependencies, bulk helper migration, frontend
changes and simulation of external workers. This proposal sets no suite runtime target.

## 4. Lifecycle & Retirement Criteria

Before acceptance, settle the utility location and clock wiring against both consumers. Hand off the helper,
its two uses and the ownership guidance together so the first delivery demonstrates reuse. If either consumer
requires global time changes or a runtime dependency, revisit the design before handoff.

To roll back, restore the two tests and their original time sources together, then remove the unused helper and
its configuration and documentation changes. Existing package helpers keep their import paths.
