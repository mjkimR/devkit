---
id: PROP-essential-package
title: Extract devkit-essential Subagents and Core Explicit Workflow Skills
summary: "Extract generic subagents from devkit-docs into a zero-dependency devkit-essential package alongside unified orchestrate, code-sweep, decision-brief, review-triage, and polish-skill assets."
status: draft                         # draft | reviewing | accepted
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
   - `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/bundle.toml:156-195` ships the 5 generic development subagents (`role-worker`, `scout`, `reviewer`, `implementer`, `moonshot`) and the context-free `orchestration` skill alongside 11 Living Spec document rules (`bundle.toml:57-129`) and the always-loaded `devkit-contract` `pytest11` plugin (`packages/devkit-docs/pyproject.toml:42-45`, `CAP-DOCS-docs-bundle`).
   - Consequently, content-only `devkit-catalog` bundles (`design-explore`, `app-uiux-improve`; `packages/devkit-catalog/README.md:25-27`) and lightweight repositories wanting generic subagents without Living Spec rules must install and select `devkit-docs`.
   - Meanwhile, `spec-orchestrate`, `spec-delegate`, `planning-worker`, `development-worker`, and `adaptive-dev` hardcode `.devkit/managed/docs/skills/orchestration/SKILL.md` (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-orchestrate/SKILL.md:10`, `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/skills/adaptive-dev/SKILL.md:24`).
2. **Duplicate skills and checklist drift across `devkit` and `../setup-scripts`**:
   - `../setup-scripts/modules/agents/skills/` maintains 9 skills outside `devkit`'s `authoring` rules and bundle test suite:
     - `../setup-scripts/modules/agents/skills/code-sweep/` (`SKILL.md:1-236` + 8 area references including `mcp-surface.md`, `docs-compress.md`, `docs-split.md`) overlaps and diverges from `devkit-catalog`'s `maintenance` (`sweep`) playbook (`packages/devkit-catalog/src/devkit_catalog/maintenance/bundle/playbooks/sweep/SKILL.md:1-130` + 5 references, `CAP-DLV-maintenance-sweep`).
     - `../setup-scripts/modules/agents/skills/orchestrate/SKILL.md:1-26` overlaps `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/skills/orchestration/SKILL.md:1-19`.
     - `../setup-scripts/modules/agents/skills/research-req/` and `research-review/` are already superseded by `devkit-catalog`'s `deep-research` bundle including cloud handoff (`packages/devkit-catalog/src/devkit_catalog/deep_research/bundle/skills/deep-research/references/cloud-handoff.md:1-78`, `CAP-DLV-deep-research`).
     - High-value standalone explicit skills (`decision-brief`, `review-triage`, `polish-skill`) exist only in `../setup-scripts` and cannot be distributed via `devkit` wheels or validated by `devkit` tests.
3. **Subagent caller guidance gap without `AGENTS.md` bloat**:
   - Outside `spec-delegate` and `adaptive-dev`, hosts only see a subagent's `name` and `<title>. <description>` (`packages/devkit-dist/src/devkit_dist/features/distribution/services/bundles/subagents.py:187-220`). Injecting subagent usage rules into `AGENTS.md` incurs a per-subagent multiplier cost (every child reads `AGENTS.md`, except `omitClaudeMd: true` on Claude Code `moonshot`), while referencing a separate guide skill inside a subagent's body fires too late (after the parent already wrote the spawn brief).

**Hypothesis**: Extracting the 5 generic subagents and 5 core explicit workflow skills into a zero-dependency `packages/devkit-essential` package—using preset separation (`subagents` auto-selected in workspaces with an unprojected managed orchestration stance document, vs opt-in `skills`), Option C + Option D caller guidance (compact brief contracts in subagent `description`s plus roster/boundary rules inside `essential:orchestrate`), and a unified `code-sweep` skill retiring `devkit-catalog:maintenance`—will decouple generic delegation from `devkit-docs`, eliminate dual checklist maintenance, and provide clean building blocks for user-global distribution (`PROP-dist-global-scope`).

## 2. Technical Spike Questions

- **Q1 (`devkit-essential` preset split and managed orchestration path)**: Separating `essential:subagents` (`auto_select = true` in workspaces: the 5 generic subagents plus an unprojected `kind = "document"` base orchestration stance file under `.devkit/managed/essential/` so `requires_context` stays `false`, adding zero `AGENTS.md` lines and zero subagent multiplier cost while keeping SDD/adaptive managed-path reads intact in CI/cloud clones) from `essential:skills` (`orchestrate`, `decision-brief`, `code-sweep`, `review-triage`, `polish-skill`; opt-in, installed at user-global scope by default to avoid cross-host skill shadowing) keeps both scopes clean. What exact preset slugs (`subagents`, `skills`, `all`) and managed document path (e.g., `.devkit/managed/essential/orchestrate.md` or `.devkit/managed/essential/docs/orchestration.md`) should be standardized?
- **Q2 (Unifying `code-sweep` and retiring `devkit-catalog:maintenance`)**: What exact mode-selection and guard contract allows `essential:code-sweep` to serve both standalone non-`devkit` checkouts (`audit` and direct `apply` across MCP surface, CLI surface, code cleanup, performance, tests, and docs drift/compress/split) and `.devkit/` workspaces (skipping `.devkit/managed/` and projected files, using `devkit rules check` / `devkit docs` when installed, and routing agreed findings into `/spec` under `sdd`), and should `devkit-dist` emit a deprecation notice when an existing `.devkit/config.toml` still selects the retired `maintenance` bundle (`CAP-DLV-maintenance-sweep`)?
- **Q3 (Option C + D caller guidance, `orchestrate` Level-2 routing, and anchor preservation)**: What exact concise brief-contract clauses fit inside the 5 subagent `description` fields (Option C), and how should `essential:orchestrate` combine the `CAP-DOCS-docs-bundle` `## Who orchestrates` nested-agent boundary phrases with the subagent roster, task-type routing (investigation, non-trivial implementation, open-ended alternative), and single skill-local `roles/code-reviewer.md` verification contract (Option D) within `authoring` bundle size rules?
- **Q4 (`devkit-catalog` migration and `role-worker` fallback)**: When `design-explore` and `app-uiux-improve` (`CAP-DLV-design-exploration`, `CAP-DLV-uiux-improvement`) migrate their delegation dependency from `docs` to `essential`'s `role-worker`, should they also permit a host general-subagent fallback when `role-worker` is absent (for example in a non-`devkit` or Antigravity global session)?

## 3. Proposed Design & Impact

### 1. New Content Package: `packages/devkit-essential`

Create `packages/devkit-essential` (`devkit_essential`) as a pure content package (`dependencies = []`, matching `CAP-DIST-content-packages` and `packages/devkit-catalog/pyproject.toml:7`) so it installs with `devkit-dist` alone (`just test-dist` remains free of `devkit-agt`).

- **Dependency integration**: Add `devkit-essential` (exact release-inventory pin, `ARCH-07-deployment`) to `packages/devkit-docs/pyproject.toml` runtime `dependencies` and `[tool.uv.sources]`, so `devkit-docs`, `devkit-spec`, and `devkit-adaptive` automatically ship `devkit-essential` without breaking existing consumers.
- **Preset scope split (`subagents` vs `skills` / `all`)**:
  - `subagents` (`auto_select = true`): deploys the 5 generic subagents plus an unprojected `kind = "document"` copy of the base orchestration stance under `.devkit/managed/essential/` (keeping `requires_context` `false` and adding zero `AGENTS.md` lines, so SDD/adaptive managed-path reads continue working in CI and cloud clones without projecting a duplicate `/orchestrate` skill into every repository).
  - `skills` (opt-in, not auto-selected in projects; installed at `--global` scope by default per `PROP-dist-global-scope`): deploys the 5 user-invocable skills below (`all` selects both `subagents` and `skills`).
- **Subagent caller guidance (Option C + Option D; zero `AGENTS.md` multiplier cost and no separate guide skill)**:
  - *Avoid `AGENTS.md` and separate guide skills*: adding rules to `AGENTS.md` multiplies token cost across every spawned subagent (`omitClaudeMd: true` on Claude Code `moonshot` being the sole exception), while referencing a separate guide skill from subagent bodies fires after the caller already wrote the spawn brief and referencing it from `description` adds a tool-call round trip to every routine spawn.
  - *Caller contract in subagent `description` (Option C)*: enrich each generic subagent's `description` (`<title>. <description>`, the only text a caller sees before spawning) with concise selection and mandatory brief inputs/exclusions (`implementer`: leaf edits with assigned write paths and verification command, no re-delegation; `role-worker`: role-file absolute path or multi-step delegation/web access; `moonshot`: omit repository paths, existing code, and rules; `scout` / `reviewer`: read-only scope and evidence criteria).
  - *Roster, task-type routing, and single `code-reviewer` role in `essential:orchestrate` (Option D — Level-2 self-contained orchestrator)*: expand `orchestrate/SKILL.md` with a concise subagent roster, boundary verification rules (disjoint write scopes, before/after `git status`/`diff` checks on `emulated`/`unverified` hosts, passing absolute role-file paths to `role-worker`, falling back to native host subagents when generic subagents are absent), and lightweight task-type routing paired with one skill-local role file `skills/orchestrate/roles/code-reviewer.md`:
    - *Investigation / analysis*: parallelize read-only `scout` calls and synthesize directly without a code-review loop.
    - *Code implementation*: dispatch `implementer` instances with disjoint write scopes and local checks, then pass `roles/code-reviewer.md` (resolved relative to `orchestrate`'s `SKILL.md`) to an independent `reviewer` (or host built-in read-only subagent fallback) for non-trivial changes, grading only reachable defects/regressions as `P1` and clear maintainability payoff as `P2`, dropping speculative guards and style nitpicks, and converging on `P1=0` within at most 2 rounds.
    - *Open-ended alternative design*: invoke `moonshot` on explicit request or major architectural forks with a repo-free brief.
    - Keep `scout`, `implementer`, and `moonshot` directly driven by their own contracts without redundant skill-local role files.
- **Generic subagents extracted from `devkit-docs`** (`packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/subagents/`):
  - Move `role-worker`, `scout`, `reviewer`, `implementer`, and `moonshot` to `packages/devkit-essential/src/devkit_essential/bundles/essential/bundle/subagents/`.
  - Keep `doc-writer` (`roles/doc-writer.md`), document instructions, templates, and Living Spec rules in `devkit-docs`.
  - Update `[subagents]` role keys and managed paths across `devkit-docs`, `devkit-spec`, `devkit-adaptive`, and `devkit-catalog` (e.g., `docs:scout` -> `essential:scout`, `.devkit/managed/docs/skills/orchestration/SKILL.md` -> the new `essential` managed document path).
- **Core explicit skills (`invocation = "user"`, `context_prerequisite = false`)**:
  - `orchestrate`: unifies `../setup-scripts/modules/agents/skills/orchestrate/SKILL.md`, the nested-agent boundary rules of `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/skills/orchestration/SKILL.md:8-11`, and the Option D Level-2 task-type routing plus `roles/code-reviewer.md` overlay above (separate from the neutral unprojected `kind = "document"` orchestration stance read by SDD/adaptive workflows).
  - `decision-brief`: absorbed from `../setup-scripts/modules/agents/skills/decision-brief/` (`SKILL.md`, `roles/challenger.md`).
  - `code-sweep`: unifies `../setup-scripts/modules/agents/skills/code-sweep/` (`SKILL.md` + 8 area references: `mcp-surface`, `cli-surface`, `code-cleanup`, `performance`, `tests`, `docs-drift`, `docs-compress`, `docs-split`) with `packages/devkit-catalog/src/devkit_catalog/maintenance/bundle/playbooks/sweep/` (`CAP-DLV-maintenance-sweep`). Detects `.devkit/` to protect receipt-owned `.devkit/managed/` and projections, run `devkit rules check` / `devkit docs` when installed, and route agreed findings into `/spec` under `sdd`, while retaining standalone `audit` and direct `apply` modes outside `devkit`.
  - `review-triage`: absorbed from `../setup-scripts/modules/agents/skills/review-triage/SKILL.md`.
  - `polish-skill`: absorbed from `../setup-scripts/modules/agents/skills/polish-skill/` (`SKILL.md`, `roles/critic.md`, `references/router-split.md`, `references/behavior-check.md`, `references/review-checklist.md`), replacing `agentkit scratch path polish-skill` (`../setup-scripts/modules/agents/skills/polish-skill/SKILL.md:40-42`) with `mktemp -d` and honoring repository-local `authoring` rules when present.

### 2. `packages/devkit-catalog` & Release Wiring Alignment

- Retire the `maintenance` bundle from `packages/devkit-catalog/` (consolidated into `essential:code-sweep`), updating `packages/devkit-catalog/pyproject.toml`, `packages/devkit-catalog/README.md`, `CAP-DLV-maintenance-sweep`, and `guides/install/bundle-recommendations.md`.
- Repoint `design-explore` and `app-uiux-improve` delegation references from `docs`'s `role-worker` to `essential`'s `role-worker`.
- Register `devkit-essential` in root `pyproject.toml`, `scripts/_lib.sh`, `scripts/releases/install.py`, `tests/e2e/smoke.sh`, `ARCH-05-1-containers`, `CAP-DOCS-docs-bundle`, and `CAP-DIST-agent-projections`.

### 3. Non-Goals

- Implementing user-global (`$HOME`) asset sync in `devkit-dist` (owned by `PROP-dist-global-scope`).
- Implementing `devkit-dispatch`, `devkit codex`, or `orchestrate-codex` (owned by `PROP-dispatch-package`).
- Porting `polish-doc`, `research-req`/`research-review` (already covered by `deep-research`), or adding any always-loaded `AGENTS.md` pointer.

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
