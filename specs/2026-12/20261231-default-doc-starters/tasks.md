---
id: TASKS-default-doc-starters
spec: SPEC-default-doc-starters
plan: PLAN-default-doc-starters
---

# Task Breakdown for `SPEC-default-doc-starters`

## Wave 1
- [ ] [T-01] Select the existing asset with core and verify installed ownership
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/`, `packages/devkit-docs/tests/integration/bundles/docs/`, `packages/devkit-docs/tests/e2e/bundles/docs/`, `packages/devkit-docs/README.md`
  - _Requirements: AC-01_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/integration/bundles/docs/test_distribution.py_
- [ ] [T-02] Protect renamed project chapters in all seed plans and test safety
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/features/distribution/usecases/sync.py`, `packages/devkit-dist/tests/integration/features/distribution/test_docs_skeleton.py`
  - _Requirements: AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-dist/tests/integration/features/distribution/test_docs_skeleton.py_
- [ ] [T-03] Migrate selection, adoption guidance and consumer expectations
  - **_Boundary**: `guides/INSTALL_GUIDE.md`, `guides/MIGRATION.md`, `guides/install/`, `packages/devkit-development/README.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/playbooks/brownfield-adoption/`, `packages/devkit-development/tests/e2e/package/test_package.py`, `tests/e2e/smoke.sh`
  - _Requirements: AC-03_
  - _Depends-On: none_
  - _Exit-Check: just lint-check_
- [ ] [T-04] Review meaningful gaps in the selected enrichment focus and verify instructions
  - **_Boundary**: `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/kit-docs-enrich/`, `bundles/devkit-essential/tests/integration/bundles/essential/`
  - _Requirements: AC-04_
  - _Depends-On: none_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected --base 7251fe189e10b28658d562a098bbc5c2c7370b99_
