---
id: TASKS-product-review
spec: SPEC-product-review
plan: PLAN-product-review
---

# Task Breakdown for `SPEC-product-review`

## Wave 1

- [x] [T-01] Ship the review router, phase guidance, orchestration reference and worked examples.
  - **_Boundary**: `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/product-review/`
  - _Requirements: AC-02, AC-03, AC-04_
  - _Depends-On: none_
  - _Exit-Check: uv run devkit sync --check_
  - **Verification** Run asset hygiene checks and trace the standalone and coordinated scenarios in the plan.
- [x] [T-02] Register the skill and verify projection, global eligibility and review instructions.
  - **_Boundary**: `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/bundle.toml`, `bundles/devkit-essential/tests/integration/bundles/essential/`
  - _Requirements: AC-01, AC-02, AC-03, AC-04_
  - _Depends-On: none_
  - _Exit-Check: just test essential_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected_
  - **Verification** Run `just test essential` including `test_product_review_skill.py` and check the default and explicit preset projections.
- [x] [T-03] Document selection, use and coordination boundaries against the shipped skill.
  - **_Boundary**: `bundles/devkit-essential/README.md`, `guides/install/bundle-recommendations.md`, `docs/architecture/ARCH-05-1-containers.md`, `docs/architecture/ARCH-05-2-components.md`, `docs/capabilities/distribution/CAP-DIST-essential-bundle.md`
  - _Requirements: AC-01, AC-02, AC-03, AC-04_
  - _Depends-On: none_
  - _Exit-Check: uv run devkit rules check_
  - **Verification** Compare the instructions with the manifest and run `uv run devkit rules check`.

## Wave handoffs

### Wave 1 / attempt 1 — green

Starting HEAD `ffa2178f5d314df51d9cea85329281bd9660406a`, observed base `main` at
`c7cd6ce27991a4ac5c04a5426c9b5ab5f14522e4`. Tasks T-01, T-02 and T-03.

1. T-01 added the router and 21 companion files under `skills/product-review/`. T-02 changed the manifest,
   explicit, eligibility and preset tests and added `test_product_review_skill.py`. T-03 updated the two
   architecture inventories, essential capability, README and preset guide. Sync updated
   `.devkit/installation.json` (sync output). The emulated host's combined diff matched the assignments,
   but cannot attribute edits inside a sibling's allowed paths independently.
2. Named the discovery reference `current-state.md` to keep its link distinct from a separate skill invocation.
3. Sync check, asset hygiene, rules, lint and types passed. Essential passed 187 tests and the affected
   selection passed 264. All 22 files matched the wheel. Traced solo validation, coordinated redesign
   and missing-role handling against the instructions.
4. No outstanding failures or deferred work.
5. Ready for independent review.
