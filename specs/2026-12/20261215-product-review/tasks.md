---
id: TASKS-product-review
spec: SPEC-product-review
plan: PLAN-product-review
---

# Task Breakdown for `SPEC-product-review`

## Wave 1

- [ ] [T-01] Ship the review router, phase guidance, orchestration reference and worked examples.
  - **_Boundary**: `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/product-review/`
  - _Requirements: AC-02, AC-03, AC-04_
  - _Depends-On: none_
  - _Exit-Check: uv run devkit sync --check_
  - **Verification** Run asset hygiene checks and trace the standalone and coordinated scenarios in the plan.
- [ ] [T-02] Register the skill and verify projection, global eligibility and review instructions.
  - **_Boundary**: `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/bundle.toml`, `bundles/devkit-essential/tests/integration/bundles/essential/`
  - _Requirements: AC-01, AC-02, AC-03, AC-04_
  - _Depends-On: none_
  - _Exit-Check: just test essential_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected_
  - **Verification** Run `just test essential` including `test_product_review_skill.py` and check the default and explicit preset projections.
- [ ] [T-03] Document selection, use and coordination boundaries against the shipped skill.
  - **_Boundary**: `bundles/devkit-essential/README.md`, `guides/install/bundle-recommendations.md`, `docs/architecture/ARCH-05-1-containers.md`, `docs/architecture/ARCH-05-2-components.md`, `docs/capabilities/distribution/CAP-DIST-essential-bundle.md`
  - _Requirements: AC-01, AC-02, AC-03, AC-04_
  - _Depends-On: none_
  - _Exit-Check: uv run devkit rules check_
  - **Verification** Compare the instructions with the manifest and run `uv run devkit rules check`.
