---
id: SPEC-workspace-layout-and-docs
title: Reorganize 0.2.0 Monorepo Package Layout, Package READMEs, and Documentation Hubs
summary: Reorganize devkit packages into 2-level role-based top-level directories for 0.2.0, rename packages/devkit to devkit-agt, cut 0.2.0 as one coordinated version baseline, standardize package READMEs as thin entry points, and give the package taxonomy one owner linked from the hubs.
status: in-progress
created: 2026-12-11
related_capabilities:
  - CAP-DIST-content-packages
  - CAP-GOV-spec-rules
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-workspace-layout-and-docs] Reorganize 0.2.0 Monorepo Package Layout, Package READMEs, and Documentation Hubs

## 1. Problem Statement & Motivation

This spec carries the accepted direction of the workspace-layout-and-docs Planning (user acceptance with handoff).
Its decisions are `ADR-workspace-root-taxonomy` and `ADR-coordinated-0-2-0-baseline`; the Living Spec targets are
`PROP-workspace-layout-and-docs-target` (`target-docs.md` beside this file). Preserved research:
`docs/materials/2026-12/20261211-workspace-layout-and-docs`.

`main` holds 13 workspace distributions in one flat `packages/` directory plus `tools/devkit-dev` and the non-member
`models/devkit-embed`. The 0.2.0 release already breaks compatibility, so the layout changes in the same release.

1. **Flat directory and naming mismatch**: `packages/` mixes runtime libraries, the platform and delivery engines,
   content-only bundles and optional CLI plugins. `packages/devkit` is the only directory whose name differs from its
   distribution (`devkit-agt`).
2. **Root names hardcoded in many places**: discovery globs in `scripts/_lib.sh`, `scripts/affected_tests.py`,
   other scripts, the devkit-dev orphan scan and many tests name `packages/` and `tools/`. A unit under a new root
   would silently drop out of full-mode tests, module discovery and the orphan scan.
3. **No single taxonomy**: root `README.md`, `ARCH-05-1-containers`, the reference index and the capabilities index
   each describe packages differently; `ARCH-05-1-containers` numbers packages by arrival.
4. **Inconsistent package READMEs**: 16 to 159 lines with no common sections, a copied `Development approach`
   paragraph in three READMEs, misplaced sections and a hardcoded `v0.1.0`.
5. **Mixed versions**: distributions sit at a mix of 0.1.6 and 0.1.7; the sealed 0.1.7 plan still names the retired
   `devkit-mcp`, and the selective release tooling has no way to bump every distribution in one release.

Python import names, distribution names, CLI commands and bundle IDs do not change.

## 2. User Stories

- **US-1**: As a developer or agent, I want each workspace unit under a role-based root whose name states its layer,
  so that I can tell its role and dependency boundary from the tree.
- **US-2**: As a maintainer, I want package roots declared once, so that adding a unit or a root needs no edit to
  discovery code and a missing unit fails loudly.
- **US-3**: As a release maintainer, I want 0.2.0 to give every distribution and bundle the same version through an
  explicit, sealed and reproducible coordinated mode, so that the 0.2 line starts from one baseline.
- **US-4**: As a reader, I want thin package READMEs and one taxonomy owner linked from the hubs, so that I find a
  package's role, commands and canonical documents without contradicting copies.

## 3. Non-Goals

1. **Scope Excluded**: renaming import namespaces, distribution names, CLI command names or bundle and preset IDs.
2. **Scope Excluded**: three-level package directories (`packages/<group>/<pkg>`).
3. **Scope Excluded**: new top-level `docs/` directories.
4. **Scope Excluded**: editing external consumer repositories (workbench, setup-scripts, autohub and other pinned
   consumers); the Host cuts them over after integration.
5. **Scope Excluded**: refreshing `handbook/`.
6. **Scope Excluded**: rewriting `specs/`, `docs/materials/` or historical ADR bodies beyond the partial-supersession
   notices and the reference repairs this change forces (an ADR pointer to an `ARCH-05-1-containers` section the
   regrouping removed).
7. **Scope Excluded**: a devkit-dev rule for README structure (the template is a review convention), a generated
   package catalog, or a change to the `quick_references` product default of `CAP-GOV-spec-rules`.
8. **Scope Excluded**: publishing 0.2.0 (tagging, building release assets, uploading); this spec commits the
   prepared plan only.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Role-based two-level layout
- **Given** the integrated tree
- **When** the workspace units are listed
- **Then** `libs/` holds exactly `devkit-advisory`, `devkit-cli`, `devkit-core`; `packages/` exactly `devkit-adaptive`,
  `devkit-agt`, `devkit-dist`, `devkit-docs`, `devkit-spec`; `bundles/` exactly `devkit-catalog`, `devkit-essential`,
  `devkit-starter`; `extensions/` exactly `devkit-dispatch`, `devkit-viewer`; `tools/` `devkit-dev`; `models/` and
  `examples/` are unchanged, `packages/devkit` does not exist, every unit directory name equals its distribution name,
  and `git log --follow` on a moved file reaches its commits before the move.

### [AC-02] One declaration of member roots
- **Given** root `pyproject.toml` `[tool.uv.workspace] members` = `libs/*`, `packages/*`, `bundles/*`, `extensions/*`,
  `tools/*`
- **When** `scripts/_lib.sh` module discovery, `scripts/affected_tests.py` (full mode and test-tree enumeration),
  `scripts/dist_only.sh`, `scripts/module.sh`, `scripts/viewer.sh`, `scripts/check_test_environment.py`,
  `tests/e2e/smoke.sh` and the devkit-dev orphan scan enumerate units
- **Then** each derives its roots from that list and finds all 14 members, and no script or devkit-dev test globs a
  hardcoded `packages/` or `tools/` root for discovery.

### [AC-03] Loud failure on an empty root
- **Given** a members pattern or a devkit-dev test discovery glob that matches no directory
- **When** the discovery runs
- **Then** it exits nonzero (script) or fails (test) with a message naming the pattern, instead of returning an empty
  set.

### [AC-04] Literal tool lists cover every member
- **Given** ruff `namespace-packages`, pyright `extraPaths` and pytest `testpaths`/`pythonpath` as literal lists
- **When** the devkit-dev integration test runs
- **Then** it passes on the repository and fails, naming the member, when a member with `src/` or `tests/` is absent
  from the pyright and pytest lists or a listed path does not exist.

### [AC-05] Root boundary check
- **Given** each member's `[project]` `dependencies` and `optional-dependencies` mapped to the root of a workspace
  member or of a `[tool.uv.sources]` path
- **When** `devkit rules check` runs `RULE-architecture`
- **Then** it reports no violation on the repository, and reports one violation naming the member and requirement when
  a `libs/` member requires anything outside `libs/`, a `packages/` member requires anything outside `libs/`,
  `packages/`, `bundles/`, `models/`, a `bundles/` member requires anything outside `bundles/`, or a member outside
  `extensions/` requires an `extensions/` member; third-party names, `[dependency-groups]` and imports are ignored.

### [AC-06] Paths follow the move
- **Given** the move of AC-01
- **When** `devkit rules check` and the confirmation search of `ADR-workspace-root-taxonomy` run
- **Then** `devkit rules check` reports 0 errors (including `RULE-code-entrypoints` over archived documents), and
  ``rg -n 'subdirectory=packages/devkit([`"#' ]|$)'`` and
  `rg -n 'packages/devkit-(advisory|cli|core|essential|catalog|starter|dispatch|viewer)\b'` with the exclusions
  `specs/**`, `docs/decisions/**`, `docs/proposals/**` (and `docs/materials/**`, `handbook/**`) match only the 0.2.0
  migration table of `guides/INSTALL_GUIDE.md` and, inside `scripts/releases/pending.json`, only its embedded
  `baseline` record: the immutable v0.1.7 inventory that `ADR-coordinated-0-2-0-baseline` keeps as the record of what
  0.1.7 shipped (a JSON scan of the plan finds no old path outside `baseline`).

### [AC-07] Runtime install hints and repository settings
- **Given** the `devkit-dist` missing-`devkit-agt` hint and the `devkit-viewer` missing-docs hint
- **When** they render
- **Then** they name `#subdirectory=packages/devkit-agt` and `#subdirectory=extensions/devkit-viewer`
  (`extensions/devkit-viewer/README.md`), the `devkit-dist` URL is unchanged, and `.devkit/config.toml`
  `RULE-document-reference` `quick_references` lists `docs/development/**/*.md`, `guides/**/*.md` and
  `<root>/*/README.md` for each member root while the product default stays unchanged.

### [AC-08] Coordinated release mode
- **Given** a completed baseline inventory and `just version-sync --baseline FILE --coordinated`
- **When** preparation runs
- **Then** every workspace distribution takes the root `VERSION` with closure reason `coordinated`, every bundle
  manifest takes the same version, the sealed plan records `mode: coordinated` under its digest, and
  `just version-check --baseline FILE`, the release build and a prepare/revert/prepare cycle reproduce the plan
  without the flag; `--coordinated` with `--check`, `build`, `publish` or `--bootstrap` exits with
  `RELEASE_OPTIONS_INVALID`.

### [AC-09] Selective rules after a coordinated baseline
- **Given** a completed coordinated plan retained and its inventory as the baseline
- **When** the next release is prepared without the flag
- **Then** the plan is selective: only payload-changed distributions and their exact-pin dependents advance, the plan
  records no coordinated mode, and unchanged bundles keep their version.

### [AC-10] The 0.2.0 plan
- **Given** the `release-inventory.json` of the v0.1.7 release as the baseline
- **When** the committed plan is checked (`just version-check --baseline <inventory>`)
- **Then** root `VERSION` is `0.2.0`, every workspace distribution and every bundle manifest is `0.2.0` with internal
  exact pins at `0.2.0`, `devkit-embed` keeps its version, the check passes without a mode flag, and `devkit-mcp`
  occurs in none of the plan's `packages`, `closure` or `requires`.

### [AC-11] Thin package READMEs
- **Given** each of the 14 workspace members' `README.md`
- **When** it is read
- **Then** it has the sections Overview, Provides, Install and Quick Start, Structure and Verification, and
  Documentation in that order, names no hardcoded release version, carries no copied `Development approach`
  paragraph, and the `devkit-catalog` README ends with `## Adding a bundle`.

### [AC-12] One taxonomy owner and hubs
- **Given** `ARCH-05-1-containers`, root `README.md`, `docs/development/reference/README.md` and
  `docs/capabilities/README.md`
- **When** they are read
- **Then** `ARCH-05-1-containers` holds the layer table (root, units, checked boundary) with layer-grouped sections and
  `devkit-adaptive` in the platform layer; the three hubs group package names by the same layer headings and link
  `ARCH-05-1-containers`; the capabilities index has an owning-package column; the reference index lists every
  package, `devkit-adaptive` in its table, and links `docs/development/reference/docs.md` and
  `docs/development/reference/spec.md` instead of the `devkit-docs` and `devkit-spec` READMEs.

### [AC-13] Release documentation
- **Given** `ARCH-07-deployment`, `docs/development/ci-cd.md` and root `README.md`
- **When** they are read
- **Then** `ARCH-07-deployment` 1.1 states the one-release coordinated exception, that the sealed plan records the
  mode, and that the option is used only for a release a decision record declares a coordinated baseline; `ci-cd.md`
  documents `--coordinated` beside the selective flow; and no document cites the missing
  `scripts/releases/baseline-v0.1.6.json`.

### [AC-14] Complete verification
- **Given** the final tree
- **When** lint, pyright, `devkit rules check`, `devkit sync --check`, `devkit generated check`,
  `just test-affected` (with its full fallback), `just test-dist` and the e2e smoke run
- **Then** each exits 0.

## 5. Assumptions

1. Members are 14 workspace distributions (13 under the role roots plus `devkit-dev`); `devkit-embed` stays a
   `[tool.uv.sources]` path, not a member.
2. The `--coordinated` option is a flag of the existing `prepare` operation of `scripts/version.py`
   (`just version-sync --baseline FILE --coordinated`); the plan field is `mode: "coordinated"` and is absent from a
   selective plan, so earlier sealed plans keep their digests.
3. The 0.2.0 plan is regenerated last, after the README edits, so its payload fingerprints match the final tree.
4. `models/devkit-embed/` is a declared exclusion of the plan; its README stays as is, so AC-11 covers the 14
   workspace members only.

## 6. Source feedback

- `FB-boundaries-cannot-name-new-top-level-roots` (repo): carried from Planning; not resolved by this spec.
