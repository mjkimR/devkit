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

- [x] [T-01] Move the units with `git mv` and rewrite every code, configuration, script and test path
  - **_Boundary**: `packages/`, `libs/`, `bundles/`, `extensions/`, `tools/devkit-dev/`, `scripts/`, `tests/`, `pyproject.toml`, `uv.lock`, `justfile`, `.github/`, `.gitignore` (scope extension: the viewer frontend ignore entries name the moved extensions/devkit-viewer/frontend path that AC-01 moves)
  - _Requirements: AC-01, AC-07_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit generated check_
  - _Exit-Check: just test devkit-dist tests/unit_
- [x] [T-02] Rewrite Living Spec entrypoints and body paths, guides and root README paths, and the 0.2.0 migration table
  - **_Boundary**: `docs/capabilities/`, `docs/usecases/`, `docs/designs/`, `docs/_archive/`, `docs/architecture/ARCH-05-1-containers.md`, `docs/architecture/ARCH-05-2-components.md`, `docs/architecture/ARCH-07-deployment.md`, `docs/development/`, `docs/domain/`, `docs/operations/`, `guides/`, `README.md`
  - _Requirements: AC-06_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check_

## Wave 2

- [x] [T-03] Derive script discovery from `[tool.uv.workspace] members` with loud failure on an empty pattern, with tests
  - **_Boundary**: `scripts/_lib.sh`, `scripts/affected_tests.py`, `scripts/dist_only.sh`, `scripts/module.sh`, `scripts/viewer.sh`, `scripts/check_test_environment.py`, `tests/e2e/smoke.sh`, `packages/devkit-agt/tests/integration/package/test_module_script.py`, `packages/devkit-agt/tests/integration/package/test_viewer_script.py`, `packages/devkit-agt/tests/integration/package/test_test_environment.py`, `packages/devkit-agt/tests/e2e/package/test_affected_tests.py`
  - _Requirements: AC-02, AC-03_
  - _Depends-On: T-01_
  - _Exit-Check: just test devkit-agt tests/integration/package/test_module_script.py tests/integration/package/test_viewer_script.py tests/integration/package/test_test_environment.py_
  - _Exit-Check: just test-e2e devkit-agt tests/e2e/package/test_affected_tests.py_
- [x] [T-04] `RULE-architecture`: members-derived orphan scan and the root boundary check; devkit-dev discovery asserts and the literal-list coverage test
  - **_Boundary**: `tools/devkit-dev/src/devkit_dev/bundle/`, `tools/devkit-dev/tests/`, `docs/architecture/ARCH-05-2-components.md`
  - _Requirements: AC-02, AC-03, AC-04, AC-05_
  - _Depends-On: T-01_
  - _Exit-Check: just test devkit-dev_
  - _Exit-Check: uv run --frozen devkit rules check_
- [x] [T-05] Coordinated mode of the release preparation, persisted in the sealed plan, with tests
  - **_Boundary**: `scripts/releases/cli.py`, `scripts/releases/prepare.py`, `scripts/releases/metadata.py`, `scripts/releases/release.py`, `packages/devkit-agt/tests/integration/package/test_selective_releases.py`, `packages/devkit-agt/tests/integration/package/test_release_cycles.py`, `packages/devkit-agt/tests/integration/package/test_version_script.py`, `packages/devkit-agt/tests/support/testsupport/releases.py`
  - _Requirements: AC-08, AC-09_
  - _Depends-On: T-01_
  - _Exit-Check: just test devkit-agt tests/integration/package/test_selective_releases.py tests/integration/package/test_release_cycles.py tests/integration/package/test_version_script.py_

## Wave 3

- [x] [T-06] Thin READMEs of the `libs/` members
  - **_Boundary**: `libs/devkit-advisory/README.md`, `libs/devkit-cli/README.md`, `libs/devkit-core/README.md`
  - _Requirements: AC-11_
  - _Depends-On: T-01_
  - _Exit-Check: uv run --frozen devkit rules check_
- [x] [T-07] Thin READMEs of `devkit-dist`, `devkit-agt` and `devkit-adaptive`
  - **_Boundary**: `packages/devkit-dist/README.md`, `packages/devkit-agt/README.md`, `packages/devkit-adaptive/README.md`
  - _Requirements: AC-11_
  - _Depends-On: T-01_
  - _Exit-Check: uv run --frozen devkit rules check_
- [x] [T-08] Thin `devkit-docs` and `devkit-spec` READMEs and their new reference pages
  - **_Boundary**: `packages/devkit-docs/README.md`, `packages/devkit-spec/README.md`, `docs/development/reference/docs.md`, `docs/development/reference/spec.md`
  - _Requirements: AC-11, AC-12_
  - _Depends-On: T-01_
  - _Exit-Check: uv run --frozen devkit rules check_
- [x] [T-09] Thin READMEs of the `bundles/` members, `## Adding a bundle` last in `devkit-catalog`
  - **_Boundary**: `bundles/devkit-essential/README.md`, `bundles/devkit-catalog/README.md`, `bundles/devkit-starter/README.md`
  - _Requirements: AC-11_
  - _Depends-On: T-01_
  - _Exit-Check: uv run --frozen devkit rules check_
- [x] [T-10] Thin READMEs of the `extensions/` members and `devkit-dev`
  - **_Boundary**: `extensions/devkit-dispatch/README.md`, `extensions/devkit-viewer/README.md`, `tools/devkit-dev/README.md`
  - _Requirements: AC-11_
  - _Depends-On: T-01_
  - _Exit-Check: uv run --frozen devkit rules check_
- [x] [T-11] Taxonomy owner `ARCH-05-1-containers` and the layer-grouped hubs
  - **_Boundary**: `docs/architecture/ARCH-05-1-containers.md`, `README.md`, `docs/development/reference/README.md`, `docs/capabilities/README.md`, `docs/decisions/2026-12/20261209-viewer-area-status-data-path.md` (scope extension: reference repair of its ARCH-05-1-containers section pointer that the layer regrouping removed), `docs/decisions/2026-12/20261209-viewer-without-harness-dependency.md` (scope extension: reference repair of its ARCH-05-1-containers section pointers that the layer regrouping removed), `docs/decisions/2026-11/20261102-document-system.md` (scope extension: reference repair of its ARCH-05-1-containers section pointer that the layer regrouping removed), `docs/decisions/2026-11/20261102-steering-documents.md` (scope extension: reference repair of its ARCH-05-1-containers section pointer that the layer regrouping removed)
  - _Requirements: AC-12_
  - _Depends-On: T-02, T-04_
  - _Exit-Check: uv run --frozen devkit rules check_

## Wave 4

- [x] [T-12] Coordinated 0.2.0 plan against the v0.1.7 inventory, `VERSION`, and the release documentation
  - **_Boundary**: `VERSION`, `scripts/releases/pending.json`, `libs/`, `packages/`, `bundles/`, `extensions/`, `tools/devkit-dev/` (scope extension: the coordinated prepare rewrites the devkit-dev bundle.toml version that AC-10 requires at 0.2.0), `uv.lock`, `docs/architecture/ARCH-07-deployment.md`, `docs/development/ci-cd.md`, `README.md`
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

### Wave 1 / attempt 1 — green

Starting HEAD `cb452b6eb`; observed base `5880ff7c13af4b56a68d89adabdbb668768a9ad6`; tasks T-01, T-02.

1. Changes: T-01 (orchestrator, serial) `git mv` of the 13 units into `libs/`, `packages/`, `bundles/`, `extensions/` with `packages/devkit` → `packages/devkit-agt`; root `pyproject.toml` (members, ruff, pyright, pytest lists); member `pyproject.toml` sibling `../devkit-core` paths; `uv.lock` (`uv lock`); `.github/workflows/ci.yml`; `.gitignore` (scope extension); `scripts/` path constants and expanded root globs (`_lib.sh`, `affected_tests.py` `HOMES_ROOTS`, `check_test_environment.py`, `viewer.sh`), `tests/e2e/smoke.sh`; runtime hints in `packages/devkit-dist/src/devkit_dist/base/errors.py` and `extensions/devkit-viewer/src/devkit_viewer/features/browse/models/errors.py`; member README relative links; test sibling lookups now resolve through the repository root (essential, catalog, adaptive, viewer, spec support), bundle-manifest globs over every member root, `test_lockstep.py` and `test_pytest_configuration.py` read the members list, `test_affected_tests.py` expected orders follow the new lexical order; `tools/devkit-dev` `testing.md` example path, `test_bundle_citations.py` glob. T-02 (leaf) Living Spec entrypoints and body paths in 70 files under `docs/capabilities`, `docs/usecases`, `docs/designs`, `docs/_archive`, `docs/development`, `ARCH-05-1-containers` (labels), `ARCH-05-2-components` (member-root paragraph), `ARCH-07-deployment` (URLs), `guides/` (0.2.0 path migration table in `guides/INSTALL_GUIDE.md`), root `README.md` paths. Orchestrator-owned: `.devkit/architecture.toml` roots, `.devkit/generated.toml` viewer paths, `.devkit/config.toml` `RULE-document-reference` `quick_references`, AGENTS.md member-root sentence. Sync output: `.devkit/installation.json`.
2. Deviations: the `CAP-DIST-in-repo-bundles` consumer example keeps its consumer `members` (only its `subdirectory=` changes); `scripts/releases/pending.json` keeps its old paths (sealed; wave 4 regenerates it).
3. Checks: `just test-affected --base cb452b6eb` `mode=full` 8787 passed, 1 failed (`test_bundle_citations.py`, fixed, 3 passed on rerun); `just test-e2e` 433 passed, 2 failed (`test_affected_tests.py` expected order, fixed, 154 passed on rerun); `just lint-check` passed; `just check` 0 errors; `devkit rules check` 0 errors; `devkit sync` wrote the receipt; `devkit generated check` reports the uncommitted receipt as stale against the starting HEAD and passes after this commit; `devkit spec wave check` valid. Unrun: none.
4. Remaining issues: none; no expected failures.
5. Next-wave inputs: T-03 replaces the expanded globs (`_lib.sh` `module_table`, `affected_tests.py` `HOMES_ROOTS`, `check_test_environment.py`) with the members declaration; T-04 replaces the devkit-dev test globs (`test_architecture.py:28`, `test_bundle_citations.py`) and the rule's `("packages", "tools")` orphan areas. Disposition: release wave 2. No user question.

### Wave 2 / attempt 1 — green

Starting HEAD `ba65f370c`; observed base `5880ff7c13af4b56a68d89adabdbb668768a9ad6`; tasks T-03, T-04, T-05.

1. Changes: T-03 `scripts/_lib.sh` (`member_patterns`; `module_table` over the members; `validate_module` surfaces discovery errors), `scripts/affected_tests.py` (`member_dirs` replaces `HOMES_ROOTS`), tests in `test_module_script.py` and `test_affected_tests.py` (14-member discovery, empty-pattern and missing-members failures; fixture workspaces declare members). T-04 `RULE-architecture` `rule.py` (`workspace_members`, members-derived orphan scan, `inspect_requirement_roots` root boundary check), its rule tests, `guide.md`, devkit-dev `test_architecture.py` and `test_bundle_citations.py` from the members, new `tests/integration/test_tool_lists.py`, `ARCH-05-2-components` boundary statement. T-05 `scripts/releases/cli.py` (`--coordinated`), `prepare.py` (mode from the flag or the same-release plan, plan `mode`), `metadata.py` (`selected(..., coordinated)`), `testsupport/releases.py` helpers and coordinated tests in `test_selective_releases.py`, `test_release_cycles.py`, `test_version_script.py`. Sync output: `.devkit/installation.json`.
2. Deviations: `scripts/check_test_environment.py`, `scripts/dist_only.sh`, `scripts/viewer.sh`, `scripts/module.sh` and `tests/e2e/smoke.sh` enumerate no units (they name specific units or call `_lib.sh`), so they stay unchanged and still derive from the members through `_lib.sh` where they discover; the rule canonicalizes requirement names with a PEP 503 normalization instead of importing `packaging` (not a runtime dependency of devkit-dev); coordinated selection lives in `metadata.selected()`.
3. Checks: `just lint-check` passed; `just check` 0 errors; `devkit rules check` 0 errors after `devkit sync`; `devkit rules test RULE-architecture` passed; `just test-affected --base ba65f370c` `mode=full` 8816 passed, 4 skipped; `just test-e2e devkit-agt tests/e2e/package/test_affected_tests.py` 158 passed; `devkit spec wave check` valid. Unrun: none.
4. Remaining issues: none; no expected failures.
5. Next-wave inputs: wave 3 READMEs and hubs use the layer table of `ADR-workspace-root-taxonomy`; T-12 runs `just version-sync --baseline <v0.1.7 release-inventory.json> --coordinated`. Disposition: release wave 3. No user question.

### Wave 3 / attempt 1 — green

Starting HEAD `a83c0679b`; observed base `5880ff7c13af4b56a68d89adabdbb668768a9ad6`; tasks T-06, T-07, T-08, T-09, T-10, T-11.

1. Changes: T-06 `libs/devkit-{advisory,cli,core}/README.md`; T-07 `packages/devkit-{dist,agt,adaptive}/README.md`; T-08 `packages/devkit-{docs,spec}/README.md` and new `docs/development/reference/docs.md` and `spec.md`; T-09 `bundles/devkit-{essential,catalog,starter}/README.md`; T-10 `extensions/devkit-{dispatch,viewer}/README.md`, `tools/devkit-dev/README.md`; T-11 `ARCH-05-1-containers` (layer table, layer-grouped sections, Mermaid subgraphs), root `README.md` Structure and Documentation, `docs/development/reference/README.md`, `docs/capabilities/README.md` (areas and owning packages). Orchestrator repairs inside the task boundaries: `reference/spec.md` drops the retired `project` readiness provider (`ARCH-05-2-components`); the `devkit-catalog` README restores the essential-bundle paragraph and the `uv run devkit add deep-research` line its content tests pin. Orchestrator-owned: AGENTS.md Packages sentence names `ARCH-05-1-containers` for roles. No sync output.
2. Deviations: `ARCH-05-1-containers` sections are unnumbered layer and unit headings, so "§2.x" citations in four historical ADR bodies (`ADR-viewer-area-status-data-path`, `ADR-viewer-without-harness-dependency`, `ADR-document-system`, `ADR-steering-documents`) name sections that no longer exist; ADR bodies keep historical text (Non-Goal 6). The reference index also lists the bundle, tool and model READMEs. Facts a README dropped exist in their CAP, ARCH or reference owner; a few with no other owner stay in their README.
3. Checks: `just lint-check` passed; `just check` 0 errors; `devkit rules check` 0 errors; `devkit sync --check` exit 0; `just test-affected --base a83c0679b` `mode=full` 8814 passed, 2 failed (catalog README content tests, fixed; `just test catalog` 106 passed). No e2e test changed.
4. Remaining issues: none; no expected failures.
5. Next-wave inputs: T-12 prepares the coordinated 0.2.0 plan on this tree. Disposition: release wave 4. No user question.

### Wave 4 / attempt 1 — green

Starting HEAD `a62a8240e`; observed base `5880ff7c13af4b56a68d89adabdbb668768a9ad6`; task T-12.

1. Changes: T-12 (orchestrator) `VERSION` 0.2.0; `just version-sync --baseline <v0.1.7 release-inventory.json asset> --coordinated` wrote every member `pyproject.toml` (version 0.2.0, exact internal pins 0.2.0), every `bundle.toml` (0.2.0), `uv.lock` and `scripts/releases/pending.json` (`release` 0.2.0, `mode` coordinated, every closure reason `coordinated`, no `devkit-mcp` in `packages` or `closure`, `devkit-embed` 0.1.0); `ARCH-07-deployment` 1.1 coordinated exception and baseline source, `docs/development/ci-cd.md` coordinated option, root `README.md` Releasing; `extensions/devkit-dispatch/tests/integration/bundles/orchestrate_codex/test_orchestrate_codex_bundle.py` bundle version literal follows the release. Sync output: `.devkit/installation.json`. The boundary of T-12 names `tools/devkit-dev/` (the release preparation rewrote `tools/devkit-dev/src/devkit_dev/bundle/bundle.toml`).
2. Deviations: the baseline file is the downloaded v0.1.7 `release-inventory.json` asset (uncommitted, under `dist/baseline/` in the documented flow); the missing `scripts/releases/baseline-v0.1.6.json` citation becomes a download/bootstrap into the ignored `dist/baseline/`, matching `.github/workflows/release.yml`.
3. Checks: `just lint-check` passed; `just check` 0 errors; `devkit rules check` 0 errors; `devkit sync --check` exit 0; `just version-check --baseline <v0.1.7 inventory>` `[VERSION: 0.2.0 state=checked packages=14]`; `just test-affected --base a62a8240e` `mode=full` 8815 passed, 1 failed (bundle version literal, fixed), rerun 8816 passed, 4 skipped; `just test-dist` 1458 passed; `just smoke` passed; `devkit generated check` passes on the committed tree. Unrun: none.
4. Remaining issues: none; no expected failures.
5. Next-wave inputs: none (final wave). Disposition: complete. No user question.
