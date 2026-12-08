---
id: SPEC-test-sweep
title: Test suite cleanup from the code-sweep tests audit
summary: 'Applies the verified test-suite findings of the code-sweep tests audit: tests that prove nothing are fixed or removed, flaky timing is made deterministic, repeated expensive setup is cached, duplicated test helpers are shared and misplaced tests move to their tier.'
status: in-progress
created: 2026-12-08
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
# [SPEC-test-sweep] Test suite cleanup from the code-sweep tests audit

## 1. Problem Statement & Motivation

A code-sweep audit of the whole test suite (main 6c6cd79b4; baseline `just test` 8324 passed, 17 skipped, about 190 s
wall with pytest-xdist) found tests that prove nothing (assertions that never run, conditions that are always true,
negative controls passing on leftover violations), load-dependent flakes from real wall-clock budgets, repeated
expensive setup (per-select workspace scans, per-test wheel builds and synced repositories), duplicated helpers across
packages, and tests in the wrong tier or package. Every finding was confirmed by an independent verifier. The finding
list with file:line evidence, the verifier verdicts and the cross-batch notes (X1-X11, including the required
application order) are `materials/findings.md` of this unit.

Agreed intent (user): apply the findings as recommended. Guards: never weaken an assertion or delete a test to make a
check pass; no ignore rules, suppressions, skips, retries or longer timeouts as a flake fix; a strengthened assertion
that turns red exposes a real defect: fix the product code when the fix is small and within the unit's scope,
otherwise record it as feedback and report it (never relax the assertion).

### Decisions (Do not re-ask; decided by: user, "as recommended")

1. **Apply without asking (auto)**: F1.1 (memoize the ROOT `Workspace` only), F1.2, F1.4, F1.6 (only :160 and :321,
   polling for leader exit), F2.1 (template copy includes `originals/`, rewrites baseline URLs), F3.1 (a fake whose
   `_remaining` does not read the real clock; never raise the budget), F3.2, F4.1 before X4, X4 (merges F4.2, F5.13,
   F4b.1), F4.4, F4b.3, F5.4 (after checking no synced file stores the absolute path), F5.9 before F5.12, F5.11,
   F7.3, X2 with F3.1, X7 (merges F8.6, F4b.12 and the two new sites), X8 before F7.4/F9.4, F8.7 within X1.
2. **Strengthen assertions** (all, including P1 F6.1, F4a.1, F7.1): F1.5, F1.8 (sites per the verifier, not :113),
   F4.8, F4a.2, F4b.5, F4b.6, F4b.7, F4b.8, F4b.9, F4b.10, F5.10, F5.16, F7.2, F8.1, F8.2 (without `ux_links`), F9.7,
   F9.8, F4.7 (drop only the status echo) and F1.3 (time only the lock wait; the 5 s budget stays).
3. **Delete or merge** (unique checks move to the survivor): F4.5 with F4.6, F5.1, F5.2, F5.3, F5.7, F5.8, F4b.2,
   F4b.4 (retargeted to the merged :133 test, with F4b.15 per X11a), F4b.13 (shared setup helper and two tests),
   F4b.14 (delete), F5.14, F9.2, F9.3. F4a.3 stays (refuted).
4. **Shared helpers and speed (all)**: X1 (core support git isolation fixture; supersedes F6.4, merges F8.5's git part
   and F8.7; do not widen an autouse fixture beyond the trees that had it except through the new shared fixture), X3
   (docs_support formal lifecycle harness; merges F5.6, F9.1, F5.5a; adaptive keeps one parameter; both approaches keep
   at least one role), X5 with F2.2 and F2.3 (content-addressed wheel cache in distsupport including mode bits; the
   small product change in `scripts/releases/prepare.py` to resolve the builder at call time; keep at least one
   uncached rebuild-equality test), F6.2 (one real put plus directly written envelopes), F2.4 (`UV_FROZEN` and
   `UV_NO_SYNC`), F7.4, F9.4, F9.5 (flush pending promises or `waitFor`, not fake timers alone), F9.6 (separate the
   real-document read from the default suite or freeze fixtures, keeping what it proves), F4b.11, F8.3 (keep as a
   quick local check: it costs under 1 s alone; no change).
5. **Tier moves, no deletion**: pure-function and in-memory tests move down (F4a.4 to devkit-docs unit for
   normalize/covers/overlaps only, F4a.5 pure subset, F4b.15, F5.15's in-process tests to integration); F1.1 lands
   before any move of `test_affected_tests.py`. The e2e subprocess CLI boundary stays (F5.5b not adopted).

## 2. User Stories

- **US-1**: As a developer or agent running the suite, I want every test to prove the behavior it names, so that a
  green run means the product works and a red run means it does not.
- **US-2**: As a developer or agent running the suite under load, I want no test to depend on wall-clock budgets,
  fixed sleeps or the calendar date, so that a failure is never noise.
- **US-3**: As a developer or agent waiting on the suite, I want expensive setup built once and shared helpers defined
  once, so that the run is faster and a helper fix lands in one place.

### Assumptions

1. F1.3 (the `< 5 s` wall-clock bound over a whole integrate in `test_base_advance.py`) falls under decision 2 by Host
   ruling: the test times only the lock wait, asserting the timeout the wait received and that it returned close to
   it, without raising the 5 s budget.
2. X1's shared git isolation fixture reaches a package tree only through that tree's root `conftest.py` importing the
   shared fixture; no other autouse fixture is widened.
3. The X3 harness lives in `docs_support` (decision 4); the adaptive and spec suites reach it through their pytest
   `pythonpath`.

## 3. Non-Goals

1. **Report-only findings stay as they are**: F1.7 (tier policy for the remaining e2e in-process tests), F3.3 (macOS
   stop grace), F4.3 and F6.3 (product deadline seams), X6's F3.1 migration to core `Deadline`, X9 (rule-test helpers
   in the public `devkit_agt` testing surface; F8.4), F9.9 (catalog test of spec wording), F8.3 (kept).
2. **No product behavior change** beyond `scripts/releases/prepare.py` resolving its builder at call time and product
   fixes a strengthened assertion proves necessary.
3. **No longer timeouts, retries, skips or suppressions** as flake fixes; X6's `< 0.5` ReDoS guard is not loosened.
4. **Test count may drop only by decision 3's deletions and merges**; every other change keeps or strengthens what a
   test proves.

## 4. Acceptance Criteria & Behavioral Contracts

Every scenario is checked on the final tree. "The finding" names the entry of `materials/findings.md` with its
verifier correction applied.

### [AC-01] P1 assertions run and fail on the defect they guard
- **Given** F6.1 (`test_cli_contract.py`), F4a.1 (`test_collection.py`) and F7.1 (`test_formal_kinds.py`)
- **When** each test runs, and again with the mutation its finding names (the inner `assert active` branch made
  unreachable, `compute.check` removed, the target violation removed while leftover violations stay)
- **Then** each test passes on the product and fails under its mutation; F6.1 patches the name the commands module
  looks up, F4a.1 asserts an incomplete pair with a second task, and F7.1 asserts the specific file and message

### [AC-02] Strengthened assertions name one exact outcome
- **Given** the decision 2 findings F1.5, F1.8 (lines 86, 92, 133, 146, 175, 185, 192), F4.8, F4a.2, F4b.5 to F4b.10,
  F5.10, F5.16, F7.2, F8.1, F8.2 (without `ux_links`), F9.7, F9.8 and F4.7
- **When** their tests run
- **Then** each asserts one exact outcome: exit `2` where the contract says `2`, a concrete exception type with one
  code per case, exact `(path, line, message)` findings instead of `any(substring)`, the named primary result and
  error content, an exact unsettled list, the `Hold:` reason, `outside_scope` with its code, the required
  instruction subset and a `--port` range message; F4.7 drops only the `status == "handed_off"` echo and keeps
  `authority` and the auto-mismatch guard
- **And** no assertion is weakened, no case is skipped, and a strengthened assertion that turns red is fixed in the
  product within scope or reported as an exposed defect

### [AC-03] Timing-dependent tests are deterministic
- **Given** F1.2, F1.5 and F1.6 (lines 160 and 321) in `isolated_execution/test_lifecycle.py`, F1.3, F3.1 with X2, F3.2,
  the X7 sites (F8.6, F4b.12, `test_kind_table.py:74`, agt `workflow/test_handoff.py:241`) and F9.5
- **When** each touched test runs 20 times in a loop over its node ID
- **Then** it passes 20 of 20; the lifecycle tests share one poll helper waiting on a gate file or leader exit
  instead of fixed sleeps, F3.1's fake `_remaining` never reads the real clock, F3.2 monkeypatches `STOP_GRACE`,
  the date sites freeze or inject the date, F9.5 flushes pending promises or uses `waitFor`, and F1.3 times only the
  lock wait, asserting it received `LOCK_WAIT` and returned close to it
- **And** no budget, timeout or retry count is raised and no skip or suppression is added; the X6 `< 0.5` guard is
  unchanged

### [AC-04] Expensive setup is built once without shared mutation
- **Given** F1.1, F1.4, F2.1 with X5, F4.1 with X4 (F4.2, F5.13, F4b.1), F4b.3, F5.4, F5.11 and F5.12 (after F5.9),
  F6.2 and F4.4
- **When** the suite runs
- **Then** F1.1 memoizes only a `Workspace` whose root is the repository root, F1.4's template is a non-autouse
  fixture used by the tests that need it, release tests copy a session template that includes `originals/` and
  rewrites baseline URLs, wheels come from a content-addressed cache keyed on content and mode bits, the spec synced
  template is session-scoped with a committed variant and every writer copies it to `tmp_path` first, F5.4 templates
  only after confirming no synced file stores the absolute workspace path, and F6.2 performs one real put plus 102
  directly written envelopes
- **And** at least one release test still compares an uncached rebuild with the cached wheel, and
  `scripts/releases/prepare.py` resolves its builder at call time with unchanged behavior otherwise

### [AC-05] Shared helpers have one definition
- **Given** X1 (core conftest and the two identical dist conftests, F8.5's git env, F8.7), X2, X3 (F5.6, F9.1, F5.5a),
  X8, F7.3, F4b.11 and F2.3
- **When** the duplicated helpers are compared after the change
- **Then** each has one definition in a support module (`coresupport.git`, `testsupport.integration`,
  `docs_support.formal_lifecycle`, `distsupport.bundle_text`, `testsupport` release helpers) that its former copies
  import; the shared git fixture strips `GIT_*` and sets `GIT_CEILING_DIRECTORIES`; the formal lifecycle harness
  keeps at least one role for each of the spec and adaptive approaches, adaptive keeping one parameter; no test
  module imports another test module or uses a fixture's `__wrapped__`
- **And** F2.4's `uv run` calls set `UV_FROZEN=1` and `UV_NO_SYNC=1`, and `uv.lock` is unchanged

### [AC-06] Only decision 3 removes or merges tests
- **Given** decision 3: F4.5 with F4.6, F5.1, F5.2, F5.3, F5.7, F5.8, F4b.2, F4b.4 (with F4b.15 per X11a), F4b.13,
  F4b.14, F5.14, F9.2 and F9.3
- **When** the final pass/fail set is compared with the baseline
- **Then** the only test IDs missing are those deletions, merges and moves, each unique check moved to its survivor;
  F4a.3 and F8.3 are unchanged

### [AC-07] Tests sit in their tier
- **Given** decision 5: F4a.4 (normalize, covers, overlaps), F4a.5's pure subset, F4b.15 and F5.15's in-process tests
- **When** the suite is collected
- **Then** those tests are collected from the devkit-docs unit tree, the devkit-spec unit tree or the devkit-spec
  integration tree with the same assertions; tests that write files stay in integration and the e2e subprocess CLI
  tests stay in e2e

### [AC-08] The complete verification holds and is compared with the baseline
- **Given** the final tree
- **When** `just lint-check`, `just check`, `uv run --frozen devkit sync --check`, `uv run --frozen devkit generated
  check`, `uv run --frozen devkit rules check`, `rules check --ci --base 144d24b6a`, `just viewer test`, `just test`,
  `just test-dist`, `just rules-test` and `just test-e2e` run
- **Then** each exits `0`; the passed and skipped counts differ from the baseline (8324 passed, 17 skipped) only by
  AC-06's removals and merges, and the wall time and the 15 slowest tests before and after are recorded in
  `materials/measurements.md`
