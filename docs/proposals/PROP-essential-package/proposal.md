---
id: PROP-essential-package
title: Extract devkit-essential Subagents and Core Explicit Workflow Skills
summary: "Extract generic subagents from devkit-docs into a zero-dependency devkit-essential package alongside unified orchestrate, code-sweep, decision-brief, review-triage, and polish-skill assets."
status: reviewing                     # draft | reviewing | accepted
created_at: 2026-12-11
target_area: capabilities/distribution/
priority: high                        # critical | high | medium | low
size: L                               # advisory estimate, gates nothing: S | M | L | XL (dependent waves)
planning_effort: medium               # low | medium | high (hint for Planning)
dev_effort: high                      # low | medium | high (hint for Development)
milestone: MS-agent-asset-consolidation
boundaries:
  owns:
    - docs/architecture/
    - docs/capabilities/distribution/
    - docs/capabilities/documents/
    - docs/capabilities/delivery/
    - docs/capabilities/harness/
    - docs/capabilities/traceability/
    - docs/usecases/
    - docs/designs/delivery/
    - docs/development/reference/
    - guides/
    - packages/
    - packages/devkit-docs/
    - packages/devkit-catalog/
    - packages/devkit-spec/
    - packages/devkit-adaptive/
    - packages/devkit/
    - scripts/
    - tests/e2e/
    - tools/devkit-dev/tests/
    - .devkit/architecture.toml
    - packages/devkit-dist/src/devkit_dist/features/distribution/services/installation/config.py
    - pyproject.toml
    - README.md
  excludes:
    - packages/devkit-dist/src/
    - packages/devkit-viewer/
    - models/devkit-embed/
    - docs/decisions/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
workflow: sdd-proposal
---

# [PROP-essential-package] Extract devkit-essential Subagents and Core Explicit Workflow Skills

## 1. Background & Hypothesis

Generic development subagents and core workflow skills are currently split across `devkit-docs`, `devkit-catalog`, and `../setup-scripts`:

1. **Misplaced generic subagents and orchestration in `devkit-docs`**:
   - `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/bundle.toml:156-195` ships the 5 generic development subagents (`role-worker`, `scout`, `reviewer`, `implementer`, `moonshot`), the context-free `orchestration` skill and the `roles` document (`doc-writer`) alongside 11 Living Spec document rules (`bundle.toml:56-127`) and the always-loaded `devkit-contract` `pytest11` plugin (`packages/devkit-docs/pyproject.toml:42-45`, `CAP-DOCS-docs-bundle`).
   - Consequently, content-only `devkit-catalog` skills that delegate to `role-worker` (`design-explore`, `app-uiux-improve`, `deep-research`; `packages/devkit-catalog/README.md:25-27`, `:62-63`; README `:76` still says design-explore needs only dist and catalog) and lightweight repositories wanting generic subagents without Living Spec rules must install and select `devkit-docs`.
   - Meanwhile, `spec-orchestrate`, `spec-delegate`, `planning-worker`, `development-worker`, and `adaptive-dev` hardcode `.devkit/managed/docs/skills/orchestration/SKILL.md` (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-orchestrate/SKILL.md:10`, `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/skills/adaptive-dev/SKILL.md:22`; full list in `materials/20261211-essential-package-evidence.md` §2).
2. **Duplicate skills and checklist drift across `devkit` and `../setup-scripts`**:
   - `../setup-scripts/modules/agents/skills/` maintains 9 skills outside `devkit`'s `authoring` rules and bundle test suite:
     - `../setup-scripts/modules/agents/skills/code-sweep/` (`SKILL.md:1-236` + 8 area references including `mcp-surface.md`, `docs-compress.md`, `docs-split.md`) overlaps and diverges from `devkit-catalog`'s `maintenance` (`sweep`) playbook (`packages/devkit-catalog/src/devkit_catalog/maintenance/bundle/playbooks/sweep/SKILL.md:1-130` + 5 references, `CAP-DLV-maintenance-sweep`).
     - `../setup-scripts/modules/agents/skills/orchestrate/SKILL.md:1-26` overlaps `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/skills/orchestration/SKILL.md:1-19`.
     - `../setup-scripts/modules/agents/skills/research-req/` and `research-review/` are already superseded by `devkit-catalog`'s `deep-research` bundle including cloud handoff (`packages/devkit-catalog/src/devkit_catalog/deep_research/bundle/skills/deep-research/references/cloud-handoff.md:1-78`, `CAP-DLV-deep-research`).
     - High-value standalone explicit skills (`decision-brief`, `review-triage`, `polish-skill`) exist only in `../setup-scripts` and cannot be distributed via `devkit` wheels or validated by `devkit` tests.
3. **Subagent caller guidance gap without `AGENTS.md` bloat**:
   - Outside `spec-delegate` and `adaptive-dev`, hosts only see a subagent's `name` and `<title>. <description>` (`packages/devkit-dist/src/devkit_dist/features/distribution/services/bundles/subagents.py:187-220`). Injecting subagent usage rules into `AGENTS.md` incurs a per-subagent multiplier cost (every child reads `AGENTS.md`, except `omitClaudeMd: true` on Claude Code `moonshot`), while referencing a separate guide skill inside a subagent's body fires too late (after the parent already wrote the spawn brief).

**Hypothesis**: Extracting the 5 generic subagents and 5 core explicit workflow skills into a zero-dependency `packages/devkit-essential` package—using preset separation (an auto-selected `essential` bundle whose default preset `subagents` carries an unprojected managed orchestration stance document, vs the opt-in `skills` preset), Option C + Option D caller guidance (compact brief contracts in subagent `description`s plus roster/boundary rules inside `essential:orchestrate`), and a unified `code-sweep` skill retiring `devkit-catalog:maintenance`—will decouple generic delegation from `devkit-docs`, eliminate dual checklist maintenance, and provide clean building blocks for user-global distribution (`PROP-dist-global-scope`).

## 2. Technical Spike Questions

- **Q1 (`devkit-essential` preset split and managed orchestration path)**: Separating `essential:subagents` (`auto_select = true` in workspaces: the 5 generic subagents plus an unprojected `kind = "document"` base orchestration stance file under `.devkit/managed/essential/` so `requires_context` stays `false`, adding zero `AGENTS.md` lines and zero subagent multiplier cost while keeping SDD/adaptive managed-path reads intact in CI/cloud clones) from `essential:skills` (`orchestrate`, `decision-brief`, `code-sweep`, `review-triage`, `polish-skill`; opt-in, installed at user-global scope by default to avoid cross-host skill shadowing) keeps both scopes clean. What exact preset slugs (`subagents`, `skills`, `all`) and managed document path (e.g., `.devkit/managed/essential/orchestrate.md` or `.devkit/managed/essential/docs/orchestration.md`) should be standardized?
- **Q2 (Unifying `code-sweep` and retiring `devkit-catalog:maintenance`)**: What exact mode-selection and guard contract allows `essential:code-sweep` to serve both standalone non-`devkit` checkouts (`audit` and direct `apply` across MCP surface, CLI surface, code cleanup, performance, tests, and docs drift/compress/split) and `.devkit/` workspaces (skipping `.devkit/managed/` and projected files, using `devkit rules check` / `devkit docs` when installed, and routing agreed findings into `/spec` under `sdd`), and should `devkit-dist` emit a deprecation notice when an existing `.devkit/config.toml` still selects the retired `maintenance` bundle (`CAP-DLV-maintenance-sweep`)?
- **Q3 (Option C + D caller guidance, `orchestrate` Level-2 routing, and anchor preservation)**: What exact concise brief-contract clauses fit inside the 5 subagent `description` fields (Option C), and how should `essential:orchestrate` combine the `CAP-DOCS-docs-bundle` `## Who orchestrates` nested-agent boundary phrases with the subagent roster, task-type routing (investigation, non-trivial implementation, open-ended alternative), and single skill-local `roles/code-reviewer.md` verification contract (Option D) within `authoring` bundle size rules?
- **Q4 (`devkit-catalog` migration and `role-worker` fallback)**: When `design-explore` and `app-uiux-improve` (`CAP-DLV-design-exploration`, `CAP-DLV-uiux-improvement`) migrate their delegation dependency from `docs` to `essential`'s `role-worker`, should they also permit a host general-subagent fallback when `role-worker` is absent (for example in a non-`devkit` or Antigravity global session)?

## 3. Proposed Design & Impact

### 1. New Content Package: `packages/devkit-essential`

Create `packages/devkit-essential` (`devkit_essential`) as a pure content package (`dependencies = []`, matching `CAP-DIST-content-packages` and `packages/devkit-catalog/pyproject.toml:7`) so it installs with `devkit-dist` alone (`just test-dist` remains free of `devkit-agt`).

- **Dependency integration**: Add `devkit-essential` (exact release-inventory pin, `ARCH-07-deployment`) to `packages/devkit-docs/pyproject.toml` runtime `dependencies` and `[tool.uv.sources]`, so `devkit-docs`, `devkit-spec`, and `devkit-adaptive` automatically ship `devkit-essential` without breaking existing consumers.
- **Preset scope split (`subagents` vs `skills`; `all` is the built-in whole-bundle selection)**: `auto_select` and `default_preset` are bundle-level keys and `all` is reserved (`materials/20261211-essential-package-evidence.md` §1), so the bundle declares `auto_select = true`, `default_preset = "subagents"` and the presets `subagents` and `skills`.
  - `subagents` (the default preset): deploys the 5 generic subagents plus an unprojected `kind = "document"` copy of the base orchestration stance under `.devkit/managed/essential/` (keeping `requires_context` `false` and adding zero `AGENTS.md` lines, so SDD/adaptive managed-path reads continue working in CI and cloud clones without projecting a duplicate `/orchestrate` skill into every repository).
  - `skills` (opt-in: a project selects `essential = ["subagents", "skills"]` or `essential = "all"`; a list naming only `skills` drops the subagents): deploys the 5 user-invocable skills below. A user-global default for it belongs to `PROP-dist-global-scope`.
- **Subagent caller guidance (Option C + Option D; zero `AGENTS.md` multiplier cost and no separate guide skill)**:
  - *Avoid `AGENTS.md` and separate guide skills*: adding rules to `AGENTS.md` multiplies token cost across every spawned subagent (`omitClaudeMd: true` on Claude Code `moonshot` being the sole exception), while referencing a separate guide skill from subagent bodies fires after the caller already wrote the spawn brief and referencing it from `description` adds a tool-call round trip to every routine spawn.
  - *Caller contract in subagent `description` (Option C)*: enrich each generic subagent's `description` (`<title>. <description>`, the only text a caller sees before spawning) with concise selection and mandatory brief inputs/exclusions (`implementer`: leaf edits with assigned write paths and verification command, no re-delegation; `role-worker`: role-file absolute path or multi-step delegation/web access; `moonshot`: omit repository paths, existing code, and rules; `scout` / `reviewer`: read-only scope and evidence criteria).
  - *Roster, task-type routing, and single `code-reviewer` role in `essential:orchestrate` (Option D — Level-2 self-contained orchestrator)*: expand `orchestrate/SKILL.md` with a concise subagent roster, boundary verification rules (disjoint write scopes, before/after `git status`/`diff` checks on `emulated`/`unverified` hosts, passing absolute role-file paths to `role-worker`, and stopping that delegation with a report naming a missing generic subagent), and lightweight task-type routing paired with one skill-local role file `skills/orchestrate/roles/code-reviewer.md`:
    - *Investigation / analysis*: parallelize read-only `scout` calls and synthesize directly without a code-review loop.
    - *Code implementation*: dispatch `implementer` instances with disjoint write scopes and local checks, then pass `roles/code-reviewer.md` (resolved relative to `orchestrate`'s `SKILL.md`) to an independent `reviewer` for non-trivial changes, grading only reachable defects/regressions as `P1` and clear maintainability payoff as `P2`, dropping speculative guards and style nitpicks, and converging on `P1=0` within at most 2 rounds.
    - *Open-ended alternative design*: invoke `moonshot` on explicit request or major architectural forks with a repo-free brief.
    - Keep `scout`, `implementer`, and `moonshot` directly driven by their own contracts without redundant skill-local role files.
- **Generic subagents extracted from `devkit-docs`** (`packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/subagents/`):
  - Move `role-worker`, `scout`, `reviewer`, `implementer`, and `moonshot` to `packages/devkit-essential/src/devkit_essential/bundles/essential/bundle/subagents/`.
  - Keep `doc-writer` (`roles/doc-writer.md`), document instructions, templates, and Living Spec rules in `devkit-docs`.
  - Update `[subagents.roles."<bundle>:<asset>"]` role keys, the `devkit-dist` config template help text, override paths and managed paths across `devkit-docs`, `devkit-spec`, `devkit-adaptive`, and `devkit-catalog` (e.g., `docs:scout` -> `essential:scout`, `.devkit/managed/docs/skills/orchestration/SKILL.md` -> the new `essential` managed document path).
- **Core explicit skills (`invocation = "user"`, `context_prerequisite = false`)**:
  - `orchestrate`: unifies `../setup-scripts/modules/agents/skills/orchestrate/SKILL.md`, the nested-agent boundary rules of `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/skills/orchestration/SKILL.md:8-11`, and the Option D Level-2 task-type routing plus `roles/code-reviewer.md` overlay above (separate from the neutral unprojected `kind = "document"` orchestration stance read by SDD/adaptive workflows).
  - `decision-brief`: absorbed from `../setup-scripts/modules/agents/skills/decision-brief/` (`SKILL.md`, `roles/challenger.md`).
  - `code-sweep`: unifies `../setup-scripts/modules/agents/skills/code-sweep/` (`SKILL.md` + 8 area references: `mcp-surface`, `cli-surface`, `code-cleanup`, `performance`, `tests`, `docs-drift`, `docs-compress`, `docs-split`) with `packages/devkit-catalog/src/devkit_catalog/maintenance/bundle/playbooks/sweep/` (`CAP-DLV-maintenance-sweep`). It carries only its area checklists and its exit conditions (verified findings, priorities, one decision round, a local run report) and prescribes no application procedure: neither the setup-scripts `apply` mode and applier subagents nor routing to `/spec`; the caller (the host or the project's workflow) decides how agreed findings are applied. Where `.devkit/` exists it treats `.devkit/managed/` and projections as read-only findings targets and uses `devkit rules check` / `devkit docs` when installed.
  - `review-triage`: absorbed from `../setup-scripts/modules/agents/skills/review-triage/SKILL.md`.
  - `polish-skill`: absorbed from `../setup-scripts/modules/agents/skills/polish-skill/` (`SKILL.md`, `roles/critic.md`, `references/router-split.md`, `references/behavior-check.md`, `references/review-checklist.md`), replacing `agentkit scratch path polish-skill` (`../setup-scripts/modules/agents/skills/polish-skill/SKILL.md:40-42`) with `mktemp -d` and honoring repository-local `authoring` rules when present.

### 2. `packages/devkit-catalog` & Release Wiring Alignment

- Retire the `maintenance` bundle from `packages/devkit-catalog/` (consolidated into `essential:code-sweep`) with no alias, stub or compatibility handling (devkit is its only user), updating `packages/devkit-catalog/pyproject.toml`, `packages/devkit-catalog/README.md`, `CAP-DLV-maintenance-sweep`, and `guides/install/bundle-recommendations.md`.
- Repoint `design-explore` and `app-uiux-improve` delegation references from `docs`'s `role-worker` to `essential`'s `role-worker`, and make `devkit-catalog` require `devkit-essential` with an exact pin so `role-worker` is present wherever the catalog is installed; by q6 the catalog thereby stops being a bundle source snapshot input (`PADR-essential-delegation-package`).
- Register `devkit-essential` in root `pyproject.toml`, `scripts/_lib.sh`, `scripts/releases/install.py`, `tests/e2e/smoke.sh`, `ARCH-05-1-containers`, `CAP-DOCS-docs-bundle`, and `CAP-DIST-agent-projections`.

### 3. Non-Goals

- Implementing user-global (`$HOME`) asset sync in `devkit-dist` (owned by `PROP-dist-global-scope`).
- Implementing `devkit-dispatch`, `devkit codex`, or `orchestrate-codex` (owned by `PROP-dispatch-package`).
- Porting `polish-doc`, `research-req`/`research-review` (already covered by `deep-research`), or adding any always-loaded `AGENTS.md` pointer.
- A bundle-retirement or deprecation mechanism in `devkit-dist` (`packages/devkit-dist/src/` stays excluded except the one config template help line).
- Removing the setup-scripts copies; the external cutover belongs to `PROP-dispatch-package`.
- An application procedure for sweep findings (direct apply, applier subagents or `/spec` routing) inside `code-sweep`.
- A host-general-subagent fallback for a missing generic subagent.

### 4. Planning Decisions

Evidence: `materials/20261211-essential-package-evidence.md`; moonshot routing: `materials/20261211-essential-package-moonshot.md`.
Living Spec drafts: `target-docs.md`; decision draft: `decisions/PADR-essential-delegation-package.md`.

1. **Bundle form (answers Q1 slugs)**: one wheel, one bundle `essential`, `auto_select = true`, `default_preset = "subagents"`, presets `subagents` and `skills`; `all` is the built-in selection, not a declared preset. Deciding driver: the stated preset separation, met with existing manifest keys and no new mechanism.
2. **Stance path (answers Q1 path)**: the stance is a `kind = "document"` asset deployed at `.devkit/managed/essential/orchestration.md`; the bundle ships no root `AGENTS.md`, instruction asset or `context_documents`, so it needs no context load and adds no guidance line. The user settled the stance reach (q5): the stance is a managed document only and `orchestrate` is user-invoked; a repository without `essential:skills` has no model-invocable stance, which is accepted (challenger-01 finding 3 closed).
3. **One stance source**: the `orchestrate` skill carries the stance from the same bundle source file as the stance document; if the manifest cannot deploy one source twice, a test asserts the two copies are byte-identical (the Essential Bundle capability **One stance source** draft). The anchor-phrase rules of `CAP-DOCS-docs-bundle` move to the stance document (answers Q3 anchor preservation).
4. **Packaging dependencies (q1, q3, q6)**: devkit-docs pins devkit-essential exactly, so devkit-spec and devkit-adaptive receive it transitively, and devkit-catalog also pins it exactly so `role-worker` is always present beside `design-explore`, `app-uiux-improve` and `deep-research`; essential is installed with every docs, spec, adaptive or catalog installation. The host-general-subagent fallback drafts and their before/after check are withdrawn; `orchestrate`, design-explore, app-uiux-improve, deep-research and discovery keep the stop-and-report clause of `ADR-generic-subagents-in-docs-bundle` for an absent subagent (for example a selection naming only `essential:skills`). The catalog pin ends the catalog's dependency-free snapshot-source contract: by the user's q6 decision `PADR-essential-delegation-package` supersedes that clause of `ADR-adaptive-dev-distribution` in part, and `CAP-DIST-in-repo-bundles#snapshot-source` stays unchanged, so creating a snapshot of the catalog is refused (no snapshot of it exists in this repository). The dependency-free clause recorded the absence of a package worth depending on, not a requirement. The catalog README and `CAP-DLV-design-exploration` stop claiming design-explore needs only dist and catalog.
5. **Role-key and override migration**: `docs:<subagent>` role keys become `essential:<subagent>` and `.devkit/overrides/docs/subagents/` becomes `.devkit/overrides/essential/subagents/`, with no alias, release notes naming both mappings, and the config template help text updated; this repeats the migration `ADR-generic-subagents-in-docs-bundle` accepted for the previous move. `doc-writer` stays in the docs bundle.
6. **Option C descriptions (answers Q3 Option C)**: each generic subagent `description` gains at most two sentences of selection and brief inputs (the Essential Bundle capability **Caller contract in descriptions** draft); no host enforces a per-field limit, and Claude Code warns only above 15,000 tokens of custom descriptions in total.
7. **One-sync upgrade (moonshot, adopted)**: a test syncs a consumer from the docs-bundle layout to the essential layout in one `devkit sync` with no conflict error, native paths unchanged and the superseded managed copies removed.
8. **Scrubbed absorption (moonshot, adopted)**: absorbed skills carry no personal path, host name, `agentkit` call, setup-scripts reference or `disable-model-invocation` frontmatter (`invocation = "user"` replaces it); `polish-skill` uses `mktemp -d`; the `code-sweep` deferral to `polish-doc` is dropped because `polish-doc` is not ported.
9. **Code-sweep structure (answers Q2)**: a router `SKILL.md` and one reference per area (`mcp-surface`, `cli-surface`, `cleanup` merging devkit `refactor` and setup-scripts `code-cleanup`, `performance`, `tests`, `docs-drift`, `docs-compress`, `docs-split`), each file within `RULE-skill-document-size`; it keeps the devkit sweep's verified findings, `P1`/`P2`/`P3` priorities with `P3` counted, one decision round, local run report and `.devkit/managed/` protection, and adds the setup-scripts-only areas and checks. By the user's q2 decision it carries only checklists and exit conditions: the run ends when every verified finding has a recorded decision or stays pending and the report is written, and it prescribes no application procedure; the setup-scripts `audit`/`apply` modes, applier subagents and the devkit `/spec` routing clause are dropped. No other rule blocks this: the routing clause belongs to `ADR-maintenance-sweep`, which the PADR supersedes in part, and the spec constitution's `/spec` entry is the caller's workflow. Answers Q2's deprecation part through decision 10.
10. **Maintenance retirement (q4)**: the `maintenance` bundle, its entry point and `.devkit/architecture.toml` data root are removed with no alias, stub, notice or compatibility handling, because devkit is its only user; a selection left behind fails `devkit sync` with the existing selection fix. `PADR-essential-delegation-package` supersedes `ADR-maintenance-sweep` in part for the playbook-to-skill move and the routing clause, and the milestone anti-rot offer moves to the `code-sweep` skill (`target-docs.md`, **Milestone code-sweep offer** draft).
11. **No sequencing dependency**: the user-global default for `essential:skills` belongs to `PROP-dist-global-scope`; this proposal ships a project opt-in preset and declares no `depends_on`. `PROP-dispatch-package` depends on this proposal. Until its setup-scripts cutover removes the same-name global symlinks, release notes tell projects not to select `essential:skills` (challenger-01 finding 2).

## 4. Lifecycle & Retirement Criteria
<!--
- Preliminary decisions: devkit spec proposal padr essential-package "<title>" --summary "<Y-statement: For <context>, we <decision>, to <quality>, accepting <downside>.>" records a PADR in decisions/.
- Research: collect benchmarks and references in materials/ (created with its first file).
- On acceptance (plan-accept): devkit spec proposal accept-plan essential-package --by user --mode accept_only, run from the base
  checkout, records gate:plan-accept and status: accepted and merges the Planning branch; an eligible draft may
  instead be accepted with devkit spec proposal accept essential-package --by user --direct --note on the base, without Planning.
  Development starts with devkit spec proposal handoff essential-package.
- On rejection: no worker runs and status: rejected is never written on the base. One base commit deletes this
  proposal and keeps what is still useful (the rejection ADR when the rejection is lasting, research, open feedback,
  the prerequisite disposition), with the user's decision and reason as a decision sentence in its message (no quote);
  then devkit worktree finish plan-essential-package --discard deletes the Planning branch unmerged.
-->
