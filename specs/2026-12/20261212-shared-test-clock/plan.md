---
id: PLAN-shared-test-clock
spec: SPEC-shared-test-clock
---

# Technical Plan for `SPEC-shared-test-clock`

## 1. Constitution & Invariant Review

No conflict. `ADR-shared-test-clock` uses the development tool allowed by `ARCH-05-2-components`.
Retain the product dependency lists and public constructors. Existing helpers keep their import paths.

## 2. Architecture Overview & Impact

- US-1 and US-3 share a single `testing.py` in `devkit_dev`. Declare the module under the tool in
  `.devkit/architecture.toml`. Expose its source on package-local pytest paths. The workspace already includes it.
- US-2 uses the scope deadline subclass only for the collector's total and compute budgets.
  Keep the source deadlines on real time so blocked Git output can still time out.
- `ARCH-05-2-components` owns utility placement. The CI/CD guide shows test imports, local clock use
  and package commands. Follow `PROP-shared-test-clock-target` for these two edits.

| Responsibility | Owner and impact | Verification |
| --- | --- | --- |
| Design | The clock and core deadline source own the in-memory arithmetic. No persisted data or cross-process contract changes. | Exercise exact cutoff values. |
| Domain | Scope collection retains the meaning of total, compute and per-source budgets. | Show finalization retains time. |
| Operations | The Git reader still uses the original timeout and cleanup path. No operator action changes. | Run both slow process group tests. |

## 3. Component & Interface Design

```text
core unit test ────┐
                   ├── FakeClock.monotonic() ← test subclass overrides Deadline._now()
scope budget test ─┘
Git source deadline ── Deadline._now() → time.monotonic()
```

```python
class FakeClock:
    def monotonic(self) -> float: ...
    def advance(self, seconds: float) -> None: ...
```

Use a fresh clock at zero. Core reads `self._now()` at construction and in `remaining()`.
Test subclasses override only this reading and capture an initialized clock.
For scope, wrap the original collector initializer and bind the test deadline in a nested
`monkeypatch.context()` only during that call. Check both budgets and the real source class
before reading. After the original read, advance by `self.compute.remaining()` without writing private state.

## 5. Error Handling & Edge Cases

Validate increments before changing the reading. Keep the existing expiry condition at zero and
the caller's error factory. Restore the collector binding even if initialization fails.
Rollback removes the test bindings and protected method together, then the helper and test paths.

## 6. Verification & Test Plan

- AC-01 and AC-02 run the tool unit tests. AC-03 runs the core unit and real integration tests.
- AC-04 and AC-05 run scope collection, including both stalled Git cases, and retain real lock tests.
- AC-06 runs both test consumers separately from their package roots and together from the workspace.
  Block the tool import in a fresh Python process for product imports. Call `scripts.affected_tests.select`
  with only the helper path as in `MAT-shared-test-clock` to separate helper coverage from core's full fallback.
- Run `just lint-check`, `just check`, `just test-affected --base main` and workspace rules.
  Reuse unchanged test results for record-only commits. No E2E paths or installed CLI behavior change.
