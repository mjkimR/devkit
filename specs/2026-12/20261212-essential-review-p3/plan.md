---
id: PLAN-essential-review-p3
spec: SPEC-essential-review-p3
---

# Technical Plan for `SPEC-essential-review-p3`

## 1. Constitution & Invariant Review

`ADR-essential-review-p3` authorizes the rubric and report changes in `CAP-DIST-essential-bundle`.
`ADR-essential-delegation-package` still governs selection and fallback. Architecture searches for orchestration,
review-triage, code-reviewer, review rounds, P1–P3 and devkit-essential found no conflicting rule.
`ARCH-04-1-ecosystem-boundaries` keeps the bundle content-only. `ARCH-04-2-delivery-policy` and
`ARCH-04-delivery-strategy` concern stored configuration and delivery review effort, both unchanged.

## 2. Architecture Overview & Impact

The handoff at `b9aca107` matches the skill and test baseline of `MAT-essential-review-p3`.
Keep each rubric local for independent installation. Check them against the same scenarios to detect drift.

- US-1, AC-01–03. The skill-local role reports each round separately. Routing in `orchestrate/SKILL.md`
  keeps the caller's list across rounds because a focused follow-up omits earlier suggestions.
- US-2, AC-01 and AC-04–06. Apply one grading pass to all sources in `review-triage/SKILL.md` before
  filtering follow-up results so a mislabeled regression survives. Keep the direct fallback.
- Design. Both reports are chat output without storage, migration or a shared mechanism. Reconcile order and
  counts in `CAP-DIST-essential-bundle` and replace draft references in `ADR-essential-review-p3`.
- Domain. The existing review priorities classify findings locally. Check AC-01 against both rubrics.
  `CAP-DLV-maintenance-sweep#priorities` governs a separate sweep.
- Operations. Routing keeps the same missing-agent path and two-round cap. Verify AC-02–03 and the stance
  equality test. No new recovery path or dependency.

## 6. Verification & Test Plan

Run `uv run pytest bundles/devkit-essential/tests/integration/bundles/essential/` for section-specific
assertions on all six scenarios. Compare sizes and counts to `MAT-essential-review-p3`. Have independent
review walk the cases because text checks cannot establish model compliance.
Run `uv run devkit rules check` and its `--phase hygiene` variant on changed files, `uv run devkit sync --check`,
`just lint-check`, `just check`, `just test-affected --base main` and its `--tier e2e` variant.
Reuse checks only for unchanged sources. Check committed changes with `uv run devkit rules check --ci --base main`.
