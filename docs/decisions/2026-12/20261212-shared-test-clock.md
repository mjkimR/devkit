---
id: ADR-shared-test-clock
title: Shared monotonic clock for Python tests
summary: "For deadline tests in multiple packages, we share a monotonic fake in devkit_dev.testing and bind it through test subclasses, to check exact expiry without a product dependency, accepting a protected clock method and package-local test paths."
proposal: SPEC-shared-test-clock
status: accepted
created_at: 2026-12-12
---

# [ADR-shared-test-clock] Shared monotonic clock for Python tests

## 1. Context & Problem Statement

Core tests need exact remaining-time assertions. Scope collection needs to expire its computation
budget while retaining time to finalize. Writing the deadline's private end time bypasses construction
and couples the scope test to the representation of a different package.

## 2. Decision Drivers

- Preserve production error factories, timeout arithmetic and the public interface.
- Share one deterministic time source across packages without a product dependency.
- Keep each test's clock isolated and make rollback local.

## 3. Considered Options

- Keep real time and mutate the end time. This leaves exact countdown behavior untested.
- Add a fake under `coresupport`. Both consumers already see it, but a general utility would
  belong to a single library's test tree and each change there would select the full suite.
- Use `devkit_dev.testing` and a protected clock method (selected). The development tool owns
  the utility. Both consumers need to resolve the tool during testing.
- Patch `time.monotonic`. This also changes unrelated code that reads the process clock.
- Pass a callable through public constructors. This expands the API and requires wiring the
  scope subclass and collector for a test-only need.

## 4. Decision Outcome

- The repository development tool owns the shared fake clock. → `ARCH-05-2-components` section 1.3 (MAY).
- Test subclasses override only the monotonic reading. Core retains the deadline calculation and
  scope retains its error factory. Each test controls a separate clock.

## 5. Consequences

Both consumers can exercise the same production calculations at exact cutoffs. The test paths
must resolve the tool when packages run separately. The protected method is invoked during
construction, so test overrides use an already initialized clock. Removing the two test bindings
and the method restores direct reads.

## 6. Confirmation

Check the core unit tests and the collection integration test in both workspace and package runs.
Review the product import graph with `RULE-architecture`. Verify that a helper-only change selects
both consuming tests and the default deadline still uses real time.
