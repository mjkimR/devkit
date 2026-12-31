---
id: TASKS-default-doc-starters
spec: SPEC-default-doc-starters
plan: PLAN-default-doc-starters
---

# Task Breakdown for `SPEC-default-doc-starters`

## Wave 1
- [x] [T-01] Select the existing asset with core and verify installed ownership
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/`, `packages/devkit-docs/tests/integration/bundles/docs/`, `packages/devkit-docs/tests/e2e/bundles/docs/`, `packages/devkit-docs/README.md`, `packages/devkit-docs/tests/integration/features/documents/test_context_documents.py`
  - _Requirements: AC-01_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/integration/bundles/docs/test_distribution.py_
- [x] [T-02] Protect renamed project chapters in all seed plans and test safety
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/features/distribution/usecases/sync.py`, `packages/devkit-dist/tests/integration/features/distribution/test_docs_skeleton.py`
  - _Requirements: AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-dist/tests/integration/features/distribution/test_docs_skeleton.py_
- [x] [T-03] Migrate selection, adoption guidance and consumer expectations
  - **_Boundary**: `guides/INSTALL_GUIDE.md`, `guides/MIGRATION.md`, `guides/install/`, `packages/devkit-development/README.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/playbooks/brownfield-adoption/`, `packages/devkit-development/tests/e2e/package/test_package.py`, `tests/e2e/smoke.sh`, `packages/devkit-development/tests/support/spec_support/context_spans.tsv`
  - _Requirements: AC-03_
  - _Depends-On: none_
  - _Exit-Check: just lint-check_
- [x] [T-04] Review meaningful gaps in the selected enrichment focus and verify instructions
  - **_Boundary**: `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/kit-docs-enrich/`, `bundles/devkit-essential/tests/integration/bundles/essential/`
  - _Requirements: AC-04_
  - _Depends-On: none_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected --base 7251fe189e10b28658d562a098bbc5c2c7370b99_

## Wave handoffs

### Wave 1 / attempt 1 — green

Starting HEAD be3c646429f92904c0a98e4005f3ce783847571c, observed base 7251fe189e10b28658d562a098bbc5c2c7370b99, tasks T-01, T-02, T-03, T-04.

1. T-01 changed the docs manifest, package and seed READMEs, the seeded system context and distribution, context and wheel tests.
   T-02 changed sync.py and test_docs_skeleton.py. T-03 updated INSTALL_GUIDE, MIGRATION, new and existing repository,
   bundle and Adaptive adoption guides, development README, brownfield playbook, test_package.py, context_spans.tsv and smoke.sh.
   T-04 changed kit-docs-enrich and test_explicit_skills.py.
   Orchestrator updated `.devkit/config.toml` and `.devkit/installation.json` (sync output).
   Emulated isolation allowed union inspection and matching writer returns, without independent attribution.
2. Full fallback exposed two additional affected test inputs. The root glossary occupies one of ten full-size slots, with the unchanged size bound. The reviewed static playbook digest changed without any Delivery.tla startup transition. No omissions. Follow-up corrections remove a fixed chapter reference and make the consumer create its own configuration.
3. Passed sync check, lint-check, check, rules, smoke, 133 focused tests including both changed E2E files, 75 source checks, six Adaptive wheel checks
   and test-affected against the observed base (full fallback, 11400 passed and 4 skipped). Core formerly selected zero starters and now installs 13.
4. No open issues or carried failures.
5. Ready for independent review. No further wave.
