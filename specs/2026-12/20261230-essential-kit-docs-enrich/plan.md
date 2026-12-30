---
id: PLAN-essential-kit-docs-enrich
spec: SPEC-essential-kit-docs-enrich
---

# Technical Plan for `SPEC-essential-kit-docs-enrich`

## 1. Constitution & Invariant Review

No conflict or new ADR. Read each original at Priority before editing.

- AC-01 — global/intent/essential-skill-invocation and global/intent/bundle-placement,
  `CAP-DIST-essential-bundle#skills-preset`, `ADR-essential-delegation-package` §4.
- AC-02 — global/intent/documents-in-development and `ADR-documentation-purpose` §4.
- AC-03 — global/intent/recurring-decisions and global/intent/docs-intents.
- AC-04 — global/intent/docs-knowledge. Skill capture has a different trigger and grants no writes here.
- AC-05 — global/intent/documentation-drift and `ADR-reconcile-settled-intent` §4.

## 2. Architecture Overview & Impact

US-1 and US-2 use one Markdown skill in the existing skills preset. Keep shared safeguards in the router
and conditional structured lookup in a local reference to keep the standalone path light.
Use `bundles/devkit-essential/tests/integration/bundles/essential/test_skills_preset.py#_assert_user_only_skills`
and existing global sync and self-containment tests. No new runtime helper, dependency, migration or feature edge.

Compare the manifest and skill to `CAP-DIST-essential-bundle` for behavior and to `ARCH-05-1-containers`
and `ARCH-05-2-components` for inventories. Update installation recommendations and package examples.
The manifest uses existing selection and projection, so no new mechanism or persisted format needs a design.
No domain identity or lifecycle changes. The agent recommends documentation changes without introducing
runtime symptoms or recovery actions, leaving operations unchanged.

## 6. Verification & Test Plan

- AC-01 — Compare the number of matching skill assets selected with registration disabled and enabled.
  Exercise actual default, opt-in, skills-only, global and user-only projections and reference parity.
- AC-02 — Replay a narrow standalone lookup with no gap and check the proposal limit and no-write boundary.
- AC-03 — Check the mode-specific hit after a broad miss and inspect filtered references against original sources.
- AC-04 — Replay the benchmark, trace and recovery cases. Check a verified finding merges by sense.
- AC-05 — Walk the warning case through authorization, source refresh and a differently phrased lookup.
  Repeat with an implementation conflict and check the agent leaves the contract intact.

Run essential integration tests, asset hygiene, sync checks, rules, `just lint-check`, `just check`,
`just test-affected` and affected E2E. Separate deterministic projection checks from judgment in scenario review.
