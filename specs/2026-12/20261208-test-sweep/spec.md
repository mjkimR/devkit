---
id: SPEC-test-sweep
title: Test suite cleanup from the code-sweep tests audit
summary: 'Applies the verified test-suite findings of the code-sweep tests audit: tests that prove nothing are fixed or removed, flaky timing is made deterministic, repeated expensive setup is cached, duplicated test helpers are shared and misplaced tests move to their tier.'
status: planned
created: 2026-12-08
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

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
   F9.8, F4.7 (drop only the status echo).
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

- **US-1**: As a developer/agent, I want to implement Test suite cleanup from the code-sweep tests audit so that system capabilities are extended.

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

### [AC-01] <scenario>
- **Given** <precondition>
- **When** <action>
- **Then** <expected result>
