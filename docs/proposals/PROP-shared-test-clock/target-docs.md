---
id: PROP-shared-test-clock-target
title: Target Living Spec Structure for PROP-shared-test-clock
status: draft
proposal: PROP-shared-test-clock
created_at: 2026-12-12
targets:
  - file: docs/architecture/ARCH-05-2-components.md
  - file: docs/development/ci-cd.md
---

# [Blueprint] PROP-shared-test-clock: Shared test infrastructure for deterministic deadline tests

The proposed documentation shows contributors where to share a concrete test utility and how to control
one deadline without changing the process clock. Planning will verify the import path in both consuming packages.

## 1. System Capabilities Plan

Keep the public API and timeout behavior unchanged. Production deadlines still read monotonic time and
expire when the remaining budget reaches zero (`libs/devkit-core/src/devkit_core/core/deadline.py:32-52`).
No capability rule changes.

## 2. Use Cases Plan

Keep the scope collection result unchanged. The integration test still uses a Git worktree and reports
`source-timeout` for comparisons with zero completed pairs
(`packages/devkit-spec/tests/integration/features/scope/test_collection.py:259-286`).
Only the way the test triggers expiry changes. No user scenario or screen changes.

## 3. Architecture & Decision Impact

Update the test layout in `ARCH-05-2-components` with the verified home of `FakeClock`.
The preferred location, `devkit_dev.testing`, follows its existing allowance for development-only utilities
shared across packages. Verify the structure declaration because `.devkit/architecture.toml:174-179`
lists only `source_index` as a root module for `devkit_dev`. Compare this option with the existing
`coresupport` import path before settling the location. Keep product runtime imports independent of both.

## 4. Development Conventions & Governance

In section 2 of `docs/development/ci-cd.md`, show one working test import and a per-test clock example.
Link to `ARCH-05-2-components` for ownership. Keep package helpers in `tests/support/` and fixture setup
in the narrowest useful `conftest.py`. Existing Git fixtures illustrate this separation
(`libs/devkit-core/tests/support/coresupport/git.py:1-7`).

Check the example under workspace and package-local pytest configurations. The workspace adds
`tools/devkit-dev/src` to the search path (`pyproject.toml:108-118`). The two package configurations
include core test support but omit that source path (`libs/devkit-core/pyproject.toml:19-22`,
`packages/devkit-spec/pyproject.toml:97-108`). Verify that both suites can import the helper without
adding it to product dependencies.

## 5. Before and After

| Test | Existing mechanism | Proposed evidence |
| --- | --- | --- |
| Core deadline | Separate tests read a five-second deadline and check an expired zero-second deadline (`libs/devkit-core/tests/integration/core/test_deadline.py:21-42`). | Advance a fresh clock to just before, exactly at and past the same deadline. Check the boundary without sleeping or changing other clocks. |
| Scope collection | The test assigns `self.compute._end = 0` after reading sources (`packages/devkit-spec/tests/integration/features/scope/test_collection.py:268-270`). | Advance the shared helper to the computation deadline while preserving the finalization reserve. Verify that the collector skips comparisons without writing private state. |

## 6. Formal Responsibility Impact and Maintenance

| Responsibility | Source and owner | Maintenance and verification |
| --- | --- | --- |
| Domain | `packages/devkit-spec/src/devkit_spec/features/scope/services/collection.py:63-65` separates computation from the total budget. | Keep both meanings. Check that computation can expire while finalization still has time. No domain model changes. |
| Design | `ARCH-05-2-components` owns utility placement. The per-test clock keeps its state in memory. | Verify the documented import against both test suites. Leave clock mechanics in source. No stored format or separate design document is needed. |
| Operations | `packages/devkit-spec/src/devkit_spec/features/scope/services/collection.py:613-619` reports a separate finalization timeout. | Retain the comparison timeout assertions and check that the test does not exhaust finalization. No operator action or recovery route changes. |
