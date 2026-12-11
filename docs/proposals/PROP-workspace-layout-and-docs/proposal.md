---
id: PROP-workspace-layout-and-docs
title: Reorganize 0.2.0 Monorepo Package Layout, Package READMEs, and Documentation Hubs
summary: "Reorganize devkit packages into 2-level role-based top-level directories for 0.2.0, rename packages/devkit to devkit-agt, standardize package READMEs as thin entry points, and consolidate package taxonomy across architecture, reference, and capability indexes."
status: reviewing                     # draft | reviewing | accepted
created_at: 2026-12-11
target_area: docs/architecture/
priority: medium                      # critical | high | medium | low
size: L                               # advisory estimate, gates nothing: S | M | L | XL
planning_effort: high                 # low | medium | high (hint for Planning)
dev_effort: high                      # low | medium | high (hint for Development)
boundaries:
  owns:
    - packages/
    - tools/
    - examples/
    - docs/architecture/
    - docs/capabilities/
    - docs/designs/
    - docs/development/
    - guides/
    - scripts/
    - tests/
    - .devkit/architecture.toml
    - .devkit/generated.toml
    - .github/
    - pyproject.toml
    - README.md
    - AGENTS.md
  excludes:
    - models/devkit-embed/
    - docs/decisions/
    - handbook/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
workflow: sdd-proposal
---

# [PROP-workspace-layout-and-docs] Reorganize 0.2.0 Monorepo Package Layout, Package READMEs, and Documentation Hubs

## 1. Background & Hypothesis

Recent package additions (`devkit-essential` and `devkit-dispatch` on `main`) brought `packages/` to 13 workspace distributions alongside `tools/devkit-dev` and `models/devkit-embed` (15 units total), exposing four structural and documentation issues ahead of `0.2.0`:

1. **Flat package directory and naming mismatch**:
   - `packages/` currently holds 13 workspace packages (`ls packages/*/pyproject.toml | wc -l` = 13: `devkit`, `devkit-adaptive`, `devkit-advisory`, `devkit-catalog`, `devkit-cli`, `devkit-core`, `devkit-dispatch`, `devkit-dist`, `devkit-docs`, `devkit-essential`, `devkit-spec`, `devkit-starter`, `devkit-viewer`) alongside `tools/devkit-dev` and `models/devkit-embed`, mixing standalone runtime libraries, core platform/harness distributions, document/delivery engines, zero-dependency content bundles, and optional CLI extension tools in one alphabetical directory.
   - `packages/devkit` is the only package directory whose folder name does not match its distribution name `devkit-agt` (`packages/devkit/pyproject.toml:2`).
   - An untracked leftover `packages/devkit-mcp/` directory containing only `__pycache__/` and `.pytest_cache/` remains locally on disk after `devkit-mcp` removal, while `scripts/releases/pending.json` still retains `packages/devkit-mcp` entries.
2. **Unclear package taxonomy across root `README.md` and `ARCH-05-1-containers`**:
   - Root `README.md:21-39` describes all 15 units in one comma-separated paragraph and omits 6 packages (`devkit-core`, `devkit-cli`, `devkit-advisory`, `devkit-docs`, `devkit-spec`, `devkit-dev`, plus `devkit-embed`) from its `## Documentation` links (`README.md:205-219`).
   - `ARCH-05-1-containers` (`docs/architecture/ARCH-05-1-containers.md:86-197`) numbers packages by historical arrival order (`2.1`–`2.8`, including `2.3.1`) and places the runtime + CLI `devkit-adaptive` package inside `2.8 Content, Opt-in and Example Packages` alongside pure content wheels.
3. **Package `README.md` inconsistency and contract drift**:
   - Across the 15 units, package READMEs range from 16 to 159 lines (`models/devkit-embed/README.md` at 16 lines to `packages/devkit-docs/README.md` at 159 lines; `wc -l models/devkit-embed/README.md packages/*/README.md tools/*/README.md`) with no common section template.
   - Verbatim `Development approach` paragraphs are duplicated across `packages/devkit/README.md:90-94`, `packages/devkit-dist/README.md:93-97`, and `packages/devkit-spec/README.md:128-132`.
   - Feature additions are appended without section headings (`packages/devkit-viewer/README.md:60-79`, `packages/devkit-dist/README.md:89-104`), `packages/devkit-catalog/README.md:106` places `## Adding a bundle` between bundle descriptions, and `packages/devkit-advisory/README.md:19` hardcodes `v0.1.0` in its install example URL.
4. **Fragmented documentation hubs**:
   - `docs/development/reference/README.md:7-29` mixes dedicated `docs/development/reference/*.md` pages with direct links to package READMEs (`devkit-cli`, `devkit-docs`, `devkit-spec`), leaves `devkit-adaptive` outside the table on a trailing bullet, and omits content and internal packages.
   - `docs/capabilities/README.md:11-48` lists 17 capability areas without mapping each area to its owning package.
5. **Preserving 2-level directory depth for `0.2.0`**:
   - Consumers pinning Git commits are insulated until upgrading to `0.2.0`, and release-wheel consumers depend on distribution/import names rather than monorepo subdirectories. Because `0.2.0` already permits breaking changes, consumers using Git `subdirectory=` URLs can update paths once at the `0.2.0` cutover.
   - Extending the existing 2-level `<role>/<package>` convention (`tools/devkit-dev`, `models/devkit-embed`) achieves physical domain separation without breaking the 214 `Path(__file__).parents[N]` root lookups (`rg -n "parents\[" packages/ tools/ scripts/ | wc -l` = 214) or `packages/devkit-dist/pyproject.toml:49`'s `../../models/devkit-embed/...` relative depth, which a 3-level `packages/<group>/<pkg>` hierarchy would break.

**Hypothesis**: Reorganizing the monorepo into 2-level role-based top-level directories (`libs/`, `packages/`, `bundles/`, `extensions/`, `tools/`, `models/`, `examples/`), renaming `packages/devkit` to `packages/devkit-agt`, standardizing every package `README.md` into a concise 5-section entry point, and consolidating `ARCH-05-1-containers`, `docs/development/reference/README.md`, `docs/capabilities/README.md`, and root `README.md` around one consistent 6-layer taxonomy will make package ownership and boundaries clear for both humans and AI agents in `0.2.0` without changing Python import names, wheel distribution names, CLI commands, or bundle IDs.

## 2. Technical Spike Questions

- **Q1 (Final 2-level directory taxonomy and `devkit-starter` disposition)**: Confirm the exact set of 2-level top-level roots (`libs/`, `packages/`, `bundles/`, `extensions/`, `tools/`, `models/`, `examples/`) versus a smaller split, confirm renaming `packages/devkit` to `packages/devkit-agt`, and decide whether `devkit-starter` stays a released wheel under `bundles/devkit-starter` or moves to `examples/devkit-starter` as a non-release example alongside `examples/bundles/`.
- **Q2 (Workspace discovery, scripts, tests, and Living Spec entrypoint migration)**: Audit every hardcoded `packages/` path and glob across `pyproject.toml`, `scripts/_lib.sh`, `scripts/affected_tests.py`, `scripts/dist_only.sh`, `scripts/viewer.sh`, `scripts/check_test_environment.py`, `tests/e2e/smoke.sh`, `.devkit/architecture.toml`, `.devkit/generated.toml`, `.github/`, Living Spec `entrypoints:` (`rg -n "packages/" docs/capabilities/ docs/designs/ | wc -l` = 486 lines), and test files (`rg -l "packages/" packages/*/tests/ | wc -l` = 77 files), and design generalized multi-root workspace discovery so adding a package in any declared root requires minimal wiring.
- **Q3 (Package `README.md` template vs `docs/development/reference/` ownership boundary)**: Settle the canonical 5-section package README template (`Overview`, `Provides`, `Install & Quick Start`, `Structure & Verification`, `Documentation`) and decide whether `devkit-docs` and `devkit-spec` receive dedicated `docs/development/reference/{docs,spec}.md` pages (keeping package READMEs thin) and whether standalone runtime libraries (`devkit-advisory`, `devkit-cli`) retain inline quick-use snippets or defer fully to `docs/development/reference/`.
- **Q4 (`0.2.0` selective-release baseline, consumer cutover, and governance enforcement)**: Define how `scripts/releases/pending.json` and `scripts/version.py` reset or rebase for `0.2.0` across relocated paths (and remove stale `devkit-mcp` entries), define the consumer Git `subdirectory=` migration instructions for `0.2.0` release notes and `guides/`, and decide whether package `README.md` structure remains a review convention or receives a lightweight `tools/devkit-dev` rule.

## 3. Proposed Design & Impact

### 1. 2-Level Role-Based Top-Level Layout (`0.2.0`)

Preserve the 2-level `<role>/<package>` directory depth (`Path(__file__).parents[N]` and `../../models/...` stay valid) while grouping the 15 workspace/model units into 6 explicit architectural layers:

| Layer | Top-Level Root | Packages | Role & Dependency Boundary |
| --- | --- | --- | --- |
| **1. Foundation & Runtime Libraries** | `libs/` | `devkit-advisory`, `devkit-cli`, `devkit-core` | Standalone consumer runtime libraries (`advisory`, `cli`) and internal shared foundation (`core`). |
| **2. Core Platform & Delivery** | `packages/` | `devkit-dist`, `devkit-agt` *(renamed from `packages/devkit`)*, `devkit-docs`, `devkit-spec`, `devkit-adaptive` | Root `devkit` CLI & asset distribution, harness engines, Living Spec document engine, and SDD / adaptive delivery approaches. |
| **3. Content Bundles (Zero-dep)** | `bundles/` | `devkit-essential`, `devkit-catalog` *(plus `devkit-starter` if kept released)* | Pure data bundles with zero runtime code dependencies, deployable with `devkit-dist` alone. |
| **4. Optional CLI Extensions** | `extensions/` | `devkit-dispatch`, `devkit-viewer` | Optional `devkit.commands` tool plugins (`devkit codex`, `devkit viewer`) mounted under `devkit`. |
| **5. Repository-Internal Tooling** | `tools/` | `devkit-dev` | Repo-only architecture/layering rules, test helpers, and release handbook playbook (never published to consumers). |
| **6. Models & Examples** | `models/`, `examples/` | `devkit-embed`, `examples/bundles/` *(and `devkit-starter` if moved from released wheels)* | Manual embedding model wheel (`models/devkit-embed`) and example/starter content. |

- **Preserved runtime contracts**: Wheel distribution names (`devkit-agt`, `devkit-dist`, etc.), Python import names (`devkit.advisory`, `devkit_core`, `devkit_cli`, `devkit_dist`, `devkit_agt`, `devkit_docs`, `devkit_spec`, `devkit_adaptive`, `devkit_essential`, `devkit_catalog`, `devkit_dispatch`, `devkit_viewer`), CLI commands, and bundle/preset IDs do not change.
- **Local cleanup note**: Remove any leftover untracked `packages/devkit-mcp/` cache directory outside versioned source migrations.

### 2. Workspace, Tooling, and Path Alignment

- **Workspace & tools config**: Update root `pyproject.toml` (`[tool.uv.workspace] members`, `ruff.namespace-packages`, `pyright.extraPaths`, `pytest.testpaths`, `pythonpath`), `.devkit/architecture.toml`, `.devkit/generated.toml`, and `.github/` workflows to cover the declared multi-root layout.
- **Generalized discovery in scripts**: Update `scripts/_lib.sh`, `scripts/affected_tests.py`, `scripts/dist_only.sh`, `scripts/viewer.sh`, `scripts/check_test_environment.py`, and `tests/e2e/smoke.sh` to discover workspace packages across all declared top-level package roots (`libs/`, `packages/`, `bundles/`, `extensions/`, `tools/`) rather than hardcoding `packages/*`.
- **Living Spec, guides, and tests**: Migrate all `entrypoints:` paths in `docs/capabilities/` and `docs/designs/`, repository path references in `tests/`, `guides/` install snippets (`#subdirectory=...`), and `0.2.0` selective-release metadata (`scripts/releases/pending.json`, removing legacy `devkit-mcp` records).

### 3. Standardized Package `README.md` Format

Apply `CAP-DOCS-documentation-ownership` single-owner placement so every package `README.md` acts as a thin, scannable entry point (roughly 40–80 lines) using a uniform 5-section skeleton:

1. **Overview**: One-sentence purpose, layer placement, and dependency boundary (what it brings and what it excludes).
2. **Provides**: Concise table of exported CLI commands, bundles/presets, or public Python entry points.
3. **Install & Quick Start**: `0.2.0` path/URL placeholder install snippet (removing hardcoded `v0.1.0` examples) and 3–5 representative commands or usage lines.
4. **Structure & Verification**: Brief `features/` or `bundles/` layout summary and `just test <short>` / `just check <short>` commands.
5. **Documentation**: Links to canonical `CAP-*` / `ARCH-*` IDs and dedicated `docs/development/reference/*.md` pages.

- Remove duplicated `Development approach` prose across `devkit-dist`, `devkit-agt`, and `devkit-spec` READMEs, give unheaded appended paragraphs proper owners in `CAP-*` or `docs/development/reference/`, and place `Adding a bundle` at the end of `devkit-catalog`'s README.

### 4. Documentation Hubs Consolidation (Within Existing `docs/` Taxonomy)

Keep the existing 14 directories in `docs/README.md` unchanged and consolidate package navigation across four hubs around the same 6-layer model:

- **`ARCH-05-1-containers`**: Replace arrival-order numbering (`2.1`–`2.8`) with 6 layer-grouped sections, 6 matching Mermaid `subgraph`s, and a top-level summary matrix table (moving `devkit-adaptive` out of the content-only bucket into Layer 2 alongside `devkit-docs` and `devkit-spec`).
- **`docs/development/reference/README.md`**: Reorganize into a complete 6-layer reference index covering all packages/modules, resolving the current split between `reference/*.md` pages and direct README links (evaluating dedicated `reference/docs.md` and `reference/spec.md` pages in Q3).
- **`docs/capabilities/README.md`**: Add an `Area -> Owning Package` mapping across all 17 capability areas (`distribution`, `governance`, `delivery`, `worktree`, `gate`, `compact`, `search`, `host`, `integration`, `generated`, `advisory`, `cli`, `collaboration`, `documents`, `harness`, `traceability`, `viewer`).
- **Root `README.md`**: Replace the single comma-separated `## Structure` paragraph with a 6-layer summary table linking to every package `README.md` (including `libs/`, `tools/`, and `models/`).

### 5. Non-Goals

- Renaming Python import namespaces/modules, wheel distribution names, CLI command names, or bundle/preset IDs.
- Introducing 3-level nested workspace package directories (`packages/<group>/<pkg>`).
- Adding new top-level `docs/` directories outside `docs/README.md`.
- Modifying external consumer repositories' `pyproject.toml` files inside a `devkit` Development worker turn.
- Refreshing `handbook/` release snapshots inside this proposal (handled on request by the `devkit-dev/handbook` playbook during `0.2.0` release preparation).

## 4. Lifecycle & Retirement Criteria
<!--
- Preliminary decisions: devkit spec proposal padr workspace-layout-and-docs "<title>" --summary "<Y-statement: For <context>, we <decision>, to <quality>, accepting <downside>.>" records a PADR in decisions/.
- Research: collect benchmarks and references in materials/ (created with its first file).
- On acceptance (plan-accept): devkit spec proposal accept-plan workspace-layout-and-docs --by user --mode accept_only, run from the base
  checkout, records gate:plan-accept and status: accepted and merges the Planning branch; an eligible draft may
  instead be accepted with devkit spec proposal accept workspace-layout-and-docs --by user --direct --note on the base, without Planning.
  Development starts with devkit spec proposal handoff workspace-layout-and-docs.
- On rejection: no worker runs and status: rejected is never written on the base. One base commit deletes this
  proposal and keeps what is still useful (the rejection ADR when the rejection is lasting, research, open feedback,
  the prerequisite disposition), with the user's decision and reason as a decision sentence in its message (no quote);
  then devkit worktree finish plan-workspace-layout-and-docs --discard deletes the Planning branch unmerged.
-->
