---
id: PROP-workspace-layout-and-docs
title: Reorganize 0.2.0 Monorepo Package Layout, Package READMEs, and Documentation Hubs
summary: "Reorganize devkit packages into 2-level role-based top-level directories for 0.2.0, rename packages/devkit to devkit-agt, cut 0.2.0 as one coordinated version baseline, standardize package READMEs as thin entry points, and give the package taxonomy one owner linked from the hubs."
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
    - docs/usecases/
    - docs/domain/
    - docs/operations/
    - docs/development/
    - docs/decisions/
    - docs/_archive/
    - guides/
    - scripts/
    - tests/
    - .devkit/architecture.toml
    - .devkit/generated.toml
    - .devkit/config.toml
    - .github/
    - pyproject.toml
    - uv.lock
    - justfile
    - VERSION
    - README.md
    - AGENTS.md
  excludes:
    - models/devkit-embed/
    - handbook/
    - specs/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
workflow: sdd-proposal
---

# [PROP-workspace-layout-and-docs] Reorganize 0.2.0 Monorepo Package Layout, Package READMEs, and Documentation Hubs

## 1. Background & Hypothesis

`main` now holds 13 workspace distributions under `packages/` (`ls packages/*/pyproject.toml` = 13) plus
`tools/devkit-dev` and the non-member `models/devkit-embed` (15 units). Recent breaking changes (agentkit retirement,
the global devkit tool, `devkit-dispatch`) already break compatibility for 0.2.0, so a breaking layout change lands in
the same release. Facts below were rechecked at the Planning head (scout-01 to scout-04).

1. **Flat package directory and naming mismatch**
   - `packages/` mixes standalone runtime libraries, the platform and delivery engines, zero-dependency content
     bundles and optional CLI plugins in one alphabetical directory.
   - `packages/devkit` is the only directory whose name differs from its distribution (`devkit-agt`,
     `packages/devkit/pyproject.toml:2`).
   - `scripts/releases/pending.json` is the sealed plan of the completed 0.1.7 release. It still holds 6 `devkit-mcp`
     occurrences (`:78`, `:241-249`, `:499`, `:663-672`) and predates `devkit-dispatch` and `devkit-essential`.
     Its seal digest refuses hand edits and no command drops a package (scout-03).
2. **Unclear package taxonomy**
   - Root `README.md` `## Structure` (`:21-52`) describes all units in one paragraph (`:23-39`), and
     `## Documentation` (`:205-219`) omits `devkit-core`, `devkit-cli`, `devkit-advisory`, `devkit-docs`,
     `devkit-spec`, `devkit-dev` and `devkit-embed`.
   - `ARCH-05-1-containers` numbers packages by arrival (`2.1`-`2.8`, with `2.3.1` for `devkit-cli`) and files the
     runtime and CLI package `devkit-adaptive` under `2.8` with pure content wheels.
3. **Package README inconsistency**
   - Package READMEs range from 16 lines (`models/devkit-embed`) to 159 (`packages/devkit-docs`), 1,128 lines in
     total, with no common section template. No template or README-structure check exists.
   - The `Development approach` paragraph is copied verbatim in `packages/devkit/README.md:90-94`,
     `packages/devkit-dist/README.md:97-101` and `packages/devkit-spec/README.md:130-134`; its owners are
     `CAP-DLV-project-policy` and `CAP-DIST-sync-and-transactions`.
   - Later additions sit under mismatched headings (`packages/devkit-viewer/README.md:60-79` under `## Layout`,
     `packages/devkit-dist/README.md:89-104` under `## Tests`). `packages/devkit-catalog/README.md:106` places
     `## Adding a bundle` between bundle descriptions. `packages/devkit-advisory/README.md:19` hardcodes `v0.1.0`.
4. **Fragmented documentation hubs**
   - `docs/development/reference/README.md:7-29` mixes reference pages with direct package README links (`:11`,
     `:24`, `:25`) and leaves `devkit-adaptive` on a trailing bullet.
   - `docs/capabilities/README.md:11-48` lists 17 areas with no owning package.
5. **Depth is load-bearing; root names are not yet declared once**
   - All `Path(__file__).parents[N]` lookups and `packages/devkit-dist/pyproject.toml:49`'s `../../models/...` stay
     valid at two levels; a three-level `packages/<group>/<pkg>` would break them.
   - The root names `packages/` and `tools/` are hardcoded in discovery globs (`scripts/_lib.sh:29`,
     `scripts/affected_tests.py` at about 15 sites), in the devkit-dev orphan scan
     (`tools/devkit-dev/src/devkit_dev/bundle/rules/architecture/rule.py:231-237`) and in about 97 test files. A
     package under a new root would silently drop out of full-mode tests, module discovery and the orphan scan
     (scout-01).

**Hypothesis**: Role-based two-level roots, the `devkit-agt` rename, one taxonomy owned by `ARCH-05-1-containers`
and linked from the hubs, thin package READMEs and one coordinated 0.2.0 version baseline make package ownership and
boundaries clear to humans and agents in 0.2.0. Python import names, distribution names, CLI commands and bundle IDs
do not change.

## 2. Technical Spike Questions (Planning status)

- **Q1 (taxonomy and `devkit-starter`)**: settled by the user: role roots (`q1`) and `devkit-starter` kept as a
  released wheel under `bundles/` (`q2`).
- **Q2 (discovery, scripts, tests, entrypoints)**: settled by Planning decisions P2-P4 (scout-01, scout-02).
- **Q3 (README template vs reference ownership)**: template settled in section 3.4, reference pages by P8; the
  restructure stays in this proposal as wave 3 (`q4`, Host).
- **Q4 (0.2.0 release baseline, consumer cutover, governance)**: the coordinated baseline was decided by the user
  (P1), with bundles included, selective rules resuming after 0.2.0 and the coordinated option kept (`q5`, user).
  Consumer cutover is section 3.6. The README structure stays a review convention (P6).

## 3. Proposed Design & Impact

### 3.1 Two-level role-based layout (`q1`, `q2`)

The layout the user chose (`q1`). `tools/`, `models/` and `examples/` already exist. Development creates the new top-level roots `libs/`, `bundles/` and `extensions/` at the repository root (they have no existing parent to name in `boundaries.owns`) and fills them only by moving units out of `packages/`:

| Layer | Root | Units | Boundary |
| --- | --- | --- | --- |
| Foundation and runtime libraries | `libs/` | `devkit-advisory`, `devkit-cli`, `devkit-core` | Checked: no requirement on a member or source outside `libs/` |
| Platform and delivery | `packages/` | `devkit-dist`, `devkit-agt` (renamed from `packages/devkit`), `devkit-docs`, `devkit-spec`, `devkit-adaptive` | Checked: no requirement on a member or source outside `libs/`, `bundles/`, `models/` (the `search` extra of `devkit-dist`) and `packages/` |
| Content bundles | `bundles/` | `devkit-essential`, `devkit-catalog`, `devkit-starter` | Checked: no requirement on a member or source outside `bundles/`. Shipped rule modules (for example `devkit-catalog`'s, which import `devkit_agt`) run inside the `devkit-agt` rule engine; imports are not checked |
| Optional CLI extensions | `extensions/` | `devkit-dispatch`, `devkit-viewer` | Checked: no unit outside `extensions/` declares a requirement on them; mounted through `devkit.commands` |
| Repository tooling | `tools/` | `devkit-dev` | Published in the release inventory, but not a consumer install target (not checked) |
| Model and examples | `models/`, `examples/` | `devkit-embed`, `examples/bundles/` | Not workspace members |

- `devkit-core` goes to `libs/`: it depends only on `devkit-advisory`, and every platform package pins it. "Internal"
  describes its API promise, not a different dependency position.
- `devkit-adaptive` goes to `packages/`, beside `devkit-spec`, as a delivery approach with runtime code and a CLI.
- `devkit-starter` stays a released wheel under `bundles/` (`q2`, user): its wheel, bundle ID and
  `devkit add starter` install path do not change.
- A "Checked" boundary is enforced by the devkit-dev architecture rule (P3) over each member's `[project]`
  `dependencies` plus `optional-dependencies`: the set `scripts/releases/identity.py` `requirements()` reads.
  `[dependency-groups]` (development-only; the bundles' dev groups name `devkit-dist`, `devkit-agt` and
  `devkit-adaptive`) and `.devkit/architecture.toml` `dependencies` are not the source. Each requirement's canonical
  name maps to a workspace member's root, or to the path of a `[tool.uv.sources]` entry for a non-member (for example
  `devkit-embed` in `models/`). Names that resolve to neither (third-party) are ignored. The check covers declared
  requirements, not imports, and a test exercises it on each root.

### 3.2 Workspace, tooling and path alignment

- **One declaration of package roots (P2)**: `[tool.uv.workspace] members` in the root `pyproject.toml` lists the
  member roots (`libs/*`, `packages/*`, `bundles/*`, `extensions/*`, `tools/*`). Release identity already reads it.
  `scripts/_lib.sh`, `scripts/affected_tests.py` (discovery, full mode, test-tree enumeration and classifiers),
  `scripts/dist_only.sh`, `scripts/module.sh`, `scripts/viewer.sh`, `scripts/check_test_environment.py`,
  `tests/e2e/smoke.sh` and the devkit-dev orphan scan derive their roots from it.
- **Literal tool lists**: ruff `namespace-packages`, pyright `extraPaths` and pytest `testpaths`/`pythonpath` stay
  literal lists. A devkit-dev integration test asserts that each lists every member that has `src/` or `tests/`.
- **Loud failure over silent gaps**: discovery globs in scripts and devkit-dev tests
  (`tools/devkit-dev/tests/integration/test_architecture.py:28,75-76`, `test_bundle_citations.py:105`) assert a
  non-empty match.
- **`.devkit/architecture.toml`** keeps its per-package `root` declarations, rewritten to the new paths. The
  architecture rule adds the root boundary check of 3.1 and needs no new top-level key (P3).
- **Repository rule settings**: `.devkit/config.toml` sets `[rules.settings.RULE-document-reference]
  quick_references`. A configured list replaces the default, so the value keeps `docs/development/**/*.md` and
  `guides/**/*.md` and adds `<root>/*/README.md` for every member root. The product default in `devkit-docs` (`document_reference.py:64`, `CAP-GOV-spec-rules`) stays
  unchanged (P4).
- **Runtime install hints**: `devkit-dist` `base/errors.py:17-18` and `devkit-viewer` `browse/models/errors.py:77,101`
  name the new `subdirectory=` paths, with their tests.
- **Living Spec**: rewrite every frontmatter `entrypoints:` path of a moved unit (CAP 179 lines in 58 files, UC 36 in
  16, DESIGN 16 in 5, counted over all units; `RULE-code-entrypoints` fails otherwise). That includes archived
  documents, which the rule also checks (`docs/_archive/usecases/viewer/UC-read-decision-supersession.md`). Also
  rewrite the body path citations of `docs/architecture/`, `docs/capabilities/`, `docs/development/`, `docs/domain/`
  and `docs/operations/`. `specs/` keeps historical paths.
- **Lockfile**: regenerate `uv.lock` with `uv lock`; never hand-edit it.

### 3.3 Coordinated 0.2.0 version baseline (P1, `q5`)

- Root `VERSION` becomes `0.2.0`, and every workspace distribution takes `0.2.0` in one release, with exact internal
  pins at `0.2.0`. `devkit-embed` (a manual model wheel recorded under `extras`) keeps its own version.
- The release tooling gains an explicit coordinated mode on the existing preparation path
  (`just version-sync --baseline FILE` with a coordinated option). It treats every workspace distribution as changed,
  recording the reason `coordinated` instead of `payload`. It also forces every bundle version to the release
  number (`q5`).
- The mode is **persisted in the sealed plan** (a plan field such as `mode: coordinated`, covered by the digest).
  `compute()` reads it from the same-release pending plan, so `just version-check`, `just release-build` (and the
  CI release workflow, which passes no mode flag) and a prepare/revert/prepare cycle reproduce the coordinated plan
  without the flag. Tests cover prepare, check and build, and prepare/revert/prepare, in coordinated mode, including
  forced bundle versions. A further test retains a completed coordinated plan, takes its inventory as the baseline and
  prepares the next release without the flag: the plan is selective (only payload-changed distributions and their
  exact-pin dependents advance; unchanged bundles keep their version).
- **After 0.2.0** (`q5`, user): the selective rules of `ADR-selective-package-versions` apply again with the 0.2.0
  inventory as the baseline. The coordinated option stays in the release tooling, tested and documented in
  `ARCH-07-deployment` 1.1 and `docs/development/ci-cd.md`. A later release uses it only when a decision record
  declares that release a coordinated baseline; that record supersedes the selective clauses for its release, as
  `PADR-coordinated-0-2-0-baseline` does for 0.2.0.
- The plan is regenerated against the completed 0.1.7 inventory: the `release-inventory.json` asset of the v0.1.7
  release, the only valid baseline source (the `pending.json` at tag `v0.1.7` is a `kind: pending` plan, which the
  inventory reader rejects). The first prepare takes the coordinated flag from the command line. The new plan's `packages`, `closure` and every `requires` hold no `devkit-mcp`. The embedded
  `baseline` copy of the 0.1.7 inventory may still name it, as an immutable record of what 0.1.7 shipped.
  Preparation refuses only a removed package that is still required, so no retirement handling is expected; a test
  asserts the absence. The sealed file is never hand-edited.
- `ARCH-07-deployment` 1.1 and `ADR-selective-package-versions` state that only changed distributions take the
  release number and that a bundle advances only on its own change (both MUST). The coordinated baseline therefore
  needs a PADR that supersedes these clauses in part (section 3.5), and `ARCH-07-deployment` 1.1 states the
  exception.
- Fix the citation of the missing `scripts/releases/baseline-v0.1.6.json` (`README.md:162-164`,
  `ARCH-07-deployment:86-98`).

### 3.4 Package README template and documentation hubs (wave 3, `q4`)

- **Thin README template** (review convention, P6), about 40-80 lines: Overview (purpose, layer, dependency
  boundary), Provides (commands, bundles or public entry points), Install and Quick Start (0.2.0 install form, no
  hardcoded old version), Structure and Verification (`just test <short>`), Documentation (canonical IDs and
  reference pages). Drop the copied `Development approach` paragraphs in favor of links to `CAP-DLV-project-policy`.
  Move misplaced paragraphs to their owners and `## Adding a bundle` to the end of the `devkit-catalog` README.
- **One taxonomy owner (P5)**: `ARCH-05-1-containers` owns the layer table of 3.1. It replaces arrival-order
  numbering with layer-grouped sections and Mermaid subgraphs and moves `devkit-adaptive` to the platform layer. Root
  `README.md` `## Structure`, `docs/development/reference/README.md` and `docs/capabilities/README.md` list package
  names and links grouped by the same layer headings and link `ARCH-05-1-containers` for roles and boundaries
  instead of restating them.
- `docs/capabilities/README.md` adds an area-to-owning-package column. `docs/development/reference/README.md` covers
  every package, including `devkit-adaptive` in its table instead of a trailing bullet.
- **Reference pages (P8)**: new `docs/development/reference/docs.md` and `docs/development/reference/spec.md` take
  the command, configuration and error reference that the thin `devkit-docs` (159 lines) and `devkit-spec` (134 lines)
  READMEs drop, and the reference index links them instead of those READMEs. `devkit-cli` (64 lines) fits the
  template and keeps its README as its reference link.
- Keep the 14 `docs/` directories unchanged.

### 3.5 Decisions recorded as PADRs

- `PADR-workspace-root-taxonomy`: the role-based roots and their checked boundaries, and the `packages/devkit-agt`
  rename. It supersedes these in part:
  - `ADR-package-ownership-and-release-version`: the clause that keeps `devkit-agt` in `packages/devkit` so
    `#subdirectory=packages/devkit` keeps working; the non-goal "renaming `packages/devkit`"; and the `subdirectory=`
    paths inside the harness install directive and tool-installation forms.
  - `ADR-internal-repository-viewer`: the location clauses placing `devkit-viewer` and its frontend under
    `packages/devkit-viewer/`.
  All other clauses remain.
- `PADR-coordinated-0-2-0-baseline`: every distribution at `0.2.0`. It supersedes in part
  `ADR-selective-package-versions`, for release 0.2.0 only: the distribution clause and the bundle clause of its
  version selection (`q5`). Selective rules resume after 0.2.0, and the coordinated option stays in the tooling.
- Existing ADR bodies keep their historical paths as records (`q3`, Host). Only partial-supersession notices are added to
  `ADR-package-ownership-and-release-version`, `ADR-internal-repository-viewer` and
  `ADR-selective-package-versions`.

### 3.6 External cutover (Host-owned, outside this repository)

Development writes none of these. The Host cuts over after integration:

- workbench `config/cli-tools.yaml:3-12`: `path: devkit/packages/devkit-dist` and the `with_editable` entries for
  `devkit-core`, `devkit-cli`, `devkit-advisory`, `devkit` (agt), `devkit-essential` and `devkit-dispatch`. It is read
  by workbench `scripts/init.py:53-65` as `uv tool install --force -e`.
- setup-scripts `modules/agents/skills/install.sh:46-54,77-87` (`DEVKIT_OWNER`, `DEVKIT_WITH`), its integration test
  `tests/integration/modules/agents/skills/test-install-skills.sh:25-27,75-77`, and `README.md:47-48`.
- workbench `README.md:45` (`subdirectory=packages/devkit-spec`).
- The user's global editable `uv tool` devkit install needs a reinstall from the new paths after the move.
- Pinned `subdirectory=` consumers whose next devkit bump past the move must change paths: autohub
  `pyproject.toml:4-14` and its checker `scripts/check-devkit.py:12-19,52-60`, which enforces the old map
  (`devkit-agt: packages/devkit`, `devkit-<name>: packages/devkit-<name>`) and would reject new pins with
  `DEVKIT_PINS_INVALID`; rside `pyproject.toml:25-37`; agents `pyproject.toml:15`; resource-indexer
  `pyproject.toml:40-46`; app-common `pyproject.toml:23-25`. Their current pinned revisions keep working.
- `guides/INSTALL_GUIDE.md` gains a 0.2.0 migration table from old to new `subdirectory=` paths that covers every
  moved or renamed unit.

### 3.7 Development waves

1. **Move**: `git mv` into the roots of 3.1 and the rename; members-derived discovery; literal tool lists; sibling
   `../<pkg>` refs (7 lines in 5 `pyproject.toml` files); `architecture.toml`, `generated.toml`, `ci.yml`; runtime
   install hints; every test path; `uv.lock`. Then Living Spec entrypoints and body paths, guides, README and hub
   *path* fixes (archived documents included), `quick_references`, AGENTS.md and `ARCH-05-2-components` layout text;
   the root boundary check; PADR supersession notices. The viewer's generated static build is regenerated or proven
   unchanged after its frontend moves (`.devkit/generated.toml`). Green on `just test-affected` (full fallback) and `devkit rules check`.
2. **Release baseline**: the coordinated mode and the regenerated plan of 3.3, `VERSION`, `ARCH-07-deployment`,
   the release section of `docs/development/ci-cd.md` and README release text.
3. **README and hubs** (3.4, `q4`): after the move wave is green, the thin package READMEs, the `ARCH-05-1-containers`
   taxonomy, the root README and the reference and capabilities indexes, and the new reference pages of P8.

### 3.8 Planning decisions

- **P1 (user, relayed by the Host)**: 0.2.0 bumps every distribution to `0.2.0` as one coordinated baseline, with no
  selective mix.
- **P2**: `[tool.uv.workspace] members` is the single declaration of package roots; no `package_roots` key in
  `.devkit/architecture.toml`, which would be a second source (scout-01).
- **P3**: the architecture rule derives its orphan-scan areas from the members and checks the declared-requirement
  root boundaries of 3.1. Driver: the hypothesis's "boundaries clear", and the moonshot's single-owner divergence.
  `devkit-dev` stays published; no driver asks to stop publishing it.
- **P4**: README coverage of `quick_references` is a repository setting; the `devkit-docs` default stays generic
  for consumer projects.
- **P5**: `ARCH-05-1-containers` owns the taxonomy; the other hubs link it instead of restating it (moonshot
  divergence: the original design stated it four times). No generated catalog or per-unit metadata table.
- **P6**: the README template is a review convention; no devkit-dev rule. No observed failure warrants a check.
- **P7**: the local `packages/devkit-mcp/` leftover no longer exists; that item is dropped.
- **P8**: wave 3 moves the reference content of the `devkit-docs` and `devkit-spec` READMEs into new
  `reference/docs.md` and `reference/spec.md` pages rather than dropping it or keeping long READMEs. Driver: the thin
  template of 3.4 and the reference index's role as the CLI/API quick reference.
- Answers `q1`-`q5` of the Planning round are recorded in `answer-01` (`q1`, `q2`, `q5` by the user; `q3`, `q4` by
  the Host) and folded into sections 3.1, 3.3, 3.4, 3.5 and 3.7 and both PADRs.

### 3.9 Non-Goals

- Renaming import namespaces, distribution names, CLI command names or bundle and preset IDs.
- Three-level package directories (`packages/<group>/<pkg>`).
- New top-level `docs/` directories.
- Editing external consumer repositories (3.6) inside a devkit Development turn.
- Refreshing `handbook/`.
- Rewriting `specs/` or historical ADR bodies.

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
