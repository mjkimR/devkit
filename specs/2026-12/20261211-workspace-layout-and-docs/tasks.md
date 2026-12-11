---
id: TASKS-workspace-layout-and-docs
spec: SPEC-workspace-layout-and-docs
plan: PLAN-workspace-layout-and-docs
---

# Task Breakdown: `SPEC-workspace-layout-and-docs` Reorganize 0.2.0 Monorepo Package Layout, Package READMEs, and Documentation Hubs

Wave 1 moves the units and rewrites every path (expand: hardcoded globs gain the new roots so every check stays
green); wave 2 replaces the hardcoded discovery with the members declaration, adds the boundary and coverage checks
and the coordinated release mode; wave 3 writes the thin READMEs, hubs and reference pages; wave 4 cuts the 0.2.0
plan last, so its payload fingerprints match the final tree. The orchestrator owns the reserved outputs `.devkit/` (`architecture.toml`, `generated.toml`, `config.toml`) and
AGENTS.md (the member-root sentence of its Architecture section), runs `devkit sync`, `uv lock` and the
release preparation and owns their outputs.

## Wave 1

- [ ] [T-01] Move the units with `git mv` and rewrite every code, configuration, script and test path
  - **_Boundary**: `packages/`, `libs/`, `bundles/`, `extensions/`, `tools/devkit-dev/`, `scripts/`, `tests/`, `pyproject.toml`, `uv.lock`, `justfile`, `.github/`
  - _Requirements: AC-01, AC-07_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit generated check_
  - _Exit-Check: just test devkit-dist tests/unit_
- [ ] [T-02] Rewrite Living Spec entrypoints and body paths, guides and root README paths, and the 0.2.0 migration table
  - **_Boundary**: `docs/capabilities/`, `docs/usecases/`, `docs/designs/`, `docs/_archive/`, `docs/architecture/ARCH-05-1-containers.md`, `docs/architecture/ARCH-05-2-components.md`, `docs/architecture/ARCH-07-deployment.md`, `docs/development/`, `docs/domain/`, `docs/operations/`, `guides/`, `README.md`
  - _Requirements: AC-06_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check_

## Wave 2

- [ ] [T-03] Derive script discovery from `[tool.uv.workspace] members` with loud failure on an empty pattern, with tests
  - **_Boundary**: `scripts/_lib.sh`, `scripts/affected_tests.py`, `scripts/dist_only.sh`, `scripts/module.sh`, `scripts/viewer.sh`, `scripts/check_test_environment.py`, `tests/e2e/smoke.sh`, `packages/devkit-agt/tests/integration/package/test_module_script.py`, `packages/devkit-agt/tests/integration/package/test_viewer_script.py`, `packages/devkit-agt/tests/integration/package/test_test_environment.py`, `packages/devkit-agt/tests/e2e/package/test_affected_tests.py`
  - _Requirements: AC-02, AC-03_
  - _Depends-On: T-01_
  - _Exit-Check: just test devkit-agt tests/integration/package/test_module_script.py tests/integration/package/test_viewer_script.py tests/integration/package/test_test_environment.py_
  - _Exit-Check: just test-e2e devkit-agt tests/e2e/package/test_affected_tests.py_
- [ ] [T-04] `RULE-architecture`: members-derived orphan scan and the root boundary check; devkit-dev discovery asserts and the literal-list coverage test
  - **_Boundary**: `tools/devkit-dev/src/devkit_dev/bundle/`, `tools/devkit-dev/tests/`, `docs/architecture/ARCH-05-2-components.md`
  - _Requirements: AC-02, AC-03, AC-04, AC-05_
  - _Depends-On: T-01_
  - _Exit-Check: just test devkit-dev_
  - _Exit-Check: uv run --frozen devkit rules check_
- [ ] [T-05] Coordinated mode of the release preparation, persisted in the sealed plan, with tests
  - **_Boundary**: `scripts/releases/cli.py`, `scripts/releases/prepare.py`, `scripts/releases/metadata.py`, `scripts/releases/release.py`, `packages/devkit-agt/tests/integration/package/test_selective_releases.py`, `packages/devkit-agt/tests/integration/package/test_release_cycles.py`, `packages/devkit-agt/tests/integration/package/test_version_script.py`, `packages/devkit-agt/tests/support/testsupport/releases.py`
  - _Requirements: AC-08, AC-09_
  - _Depends-On: T-01_
  - _Exit-Check: just test devkit-agt tests/integration/package/test_selective_releases.py tests/integration/package/test_release_cycles.py tests/integration/package/test_version_script.py_

## Wave 3

- [ ] [T-06] Thin READMEs of the `libs/` members
  - **_Boundary**: `libs/devkit-advisory/README.md`, `libs/devkit-cli/README.md`, `libs/devkit-core/README.md`
  - _Requirements: AC-11_
  - _Depends-On: T-01_
  - _Exit-Check: uv run --frozen devkit rules check_
- [ ] [T-07] Thin READMEs of `devkit-dist`, `devkit-agt` and `devkit-adaptive`
  - **_Boundary**: `packages/devkit-dist/README.md`, `packages/devkit-agt/README.md`, `packages/devkit-adaptive/README.md`
  - _Requirements: AC-11_
  - _Depends-On: T-01_
  - _Exit-Check: uv run --frozen devkit rules check_
- [ ] [T-08] Thin `devkit-docs` and `devkit-spec` READMEs and their new reference pages
  - **_Boundary**: `packages/devkit-docs/README.md`, `packages/devkit-spec/README.md`, `docs/development/reference/docs.md`, `docs/development/reference/spec.md`
  - _Requirements: AC-11, AC-12_
  - _Depends-On: T-01_
  - _Exit-Check: uv run --frozen devkit rules check_
- [ ] [T-09] Thin READMEs of the `bundles/` members, `## Adding a bundle` last in `devkit-catalog`
  - **_Boundary**: `bundles/devkit-essential/README.md`, `bundles/devkit-catalog/README.md`, `bundles/devkit-starter/README.md`
  - _Requirements: AC-11_
  - _Depends-On: T-01_
  - _Exit-Check: uv run --frozen devkit rules check_
- [ ] [T-10] Thin READMEs of the `extensions/` members and `devkit-dev`
  - **_Boundary**: `extensions/devkit-dispatch/README.md`, `extensions/devkit-viewer/README.md`, `tools/devkit-dev/README.md`
  - _Requirements: AC-11_
  - _Depends-On: T-01_
  - _Exit-Check: uv run --frozen devkit rules check_
- [ ] [T-11] Taxonomy owner `ARCH-05-1-containers` and the layer-grouped hubs
  - **_Boundary**: `docs/architecture/ARCH-05-1-containers.md`, `README.md`, `docs/development/reference/README.md`, `docs/capabilities/README.md`
  - _Requirements: AC-12_
  - _Depends-On: T-02, T-04_
  - _Exit-Check: uv run --frozen devkit rules check_

## Wave 4

- [ ] [T-12] Coordinated 0.2.0 plan against the v0.1.7 inventory, `VERSION`, and the release documentation
  - **_Boundary**: `VERSION`, `scripts/releases/pending.json`, `libs/`, `packages/`, `bundles/`, `extensions/`, `tools/devkit-dev/pyproject.toml`, `uv.lock`, `docs/architecture/ARCH-07-deployment.md`, `docs/development/ci-cd.md`, `README.md`
  - _Requirements: AC-10, AC-13, AC-14_
  - _Depends-On: T-05, T-06, T-07, T-08, T-09, T-10, T-11_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: uv run --frozen devkit rules check_
  - _Exit-Check: uv run --frozen devkit sync --check_
  - _Exit-Check: uv run --frozen devkit generated check_
  - _Exit-Check: just test-affected_
  - _Exit-Check: just test-dist_
  - _Exit-Check: just smoke_

## Wave handoffs
