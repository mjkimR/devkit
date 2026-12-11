---
id: PROP-dist-global-scope
title: User-Global Asset Synchronization Scope in devkit-dist
summary: "Add an isolated, receipt-tracked user-global distribution scope to devkit-dist with per-host HOME projections, standalone asset-kind guards, global subagent contract headers, and overlap notices."
status: reviewing                       # draft | reviewing | accepted
created_at: 2026-12-11
target_area: capabilities/distribution/
priority: high                        # critical | high | medium | low
size: M                               # advisory estimate, gates nothing: S | M | L | XL (dependent waves)
planning_effort: high                 # low | medium | high (hint for Planning)
dev_effort: high                      # low | medium | high (hint for Development)
milestone: MS-agent-asset-consolidation
boundaries:
  owns:
    - docs/architecture/
    - docs/capabilities/distribution/
    - docs/development/reference/
    - guides/
    - packages/devkit-dist/
    - tests/e2e/
    - README.md
  excludes:
    - packages/devkit/
    - packages/devkit-docs/
    - packages/devkit-spec/
    - packages/devkit-adaptive/
    - packages/devkit-catalog/
    - packages/devkit-viewer/
    - models/devkit-embed/
    - docs/decisions/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
workflow: sdd-proposal
---

# [PROP-dist-global-scope] User-Global Asset Synchronization Scope in devkit-dist

## 1. Background & Hypothesis

`devkit-dist` currently operates exclusively on project workspaces:

1. **Workspace-only preconditions and relative projections**:
   - Host and distribution commands require a workspace `.devkit/` directory (`packages/devkit-dist/src/devkit_dist/features/host/services/project.py:10-17`) and project only into repository-relative `NATIVE_DIRS` where Codex and Antigravity share `.agents/skills` (`packages/devkit-dist/src/devkit_dist/features/distribution/models/settings.py:8-12`, `CAP-DIST-agent-projections`).
2. **Unmanaged `$HOME` symlinking and stale links in `../setup-scripts`**:
   - `../setup-scripts/modules/agents/skills/install.sh:200-229` links skills into `~/.gemini/config/skills`, `~/.claude/skills`, and `~/.codex/skills` without a receipt or transaction journal, leaving orphaned broken symlinks in `$HOME` whenever skills are retired or renamed.
3. **Broken workspace-relative `Role contract:` header outside `.devkit/` repositories**:
   - `packages/devkit-dist/src/devkit_dist/features/distribution/services/bundles/subagents.py:188` prefixes every projected subagent prompt with `Role contract: .devkit/managed/<bundle>/subagents/<role>.md`. When a subagent is projected globally and spawned inside a non-`devkit` repository, `.devkit/managed/` does not exist there.
4. **Cross-host Global/Local precedence asymmetry**:
   - Host behavior differs when the same asset name exists in both `$HOME` and a repository:
     - *Subagents (`Local > Global`)*: Claude Code (`.claude/agents/` > `~/.claude/agents/`) and Codex (`.codex/agents/` > `~/.codex/agents/`) prioritize project subagents over user-global ones, preserving per-repo `[subagents]` model levels and `devkit override` customizations.
     - *Skills (asymmetric across hosts)*: Antigravity resolves `Workspace > Global` (`.agents/skills/` > `~/.gemini/config/skills/`), Codex executes `Repo > User` but can display duplicate entries in the `$` picker UI when both scopes deploy the same skill, and Claude Code resolves `Personal (~/.claude/skills/) > Project (.claude/skills/)`, shadowing project-local skills and overrides.

**Hypothesis**: Adding an isolated, receipt-tracked user-global scope to `packages/devkit-dist`—with per-host `$HOME` projection paths, strict eligibility guards refusing project-bound assets, valid global `Role contract:` rendering, and cross-scope `GLOBAL_SKILL_OVERLAP` notices—will let personal standalone skills and subagents be managed transactionally across every repository while keeping workspace sync (`CAP-DIST-sync-and-transactions`) and `just test-dist` completely independent.

## 2. Technical Spike Questions

- **Q1 (CLI grammar and global state root)**: Should user-global distribution use a dedicated `devkit global ...` subcommand group or a `--global` (`-g`) flag on `sync`/`add`/`remove`/`status`/`override`, and should global configuration, `installation.json` receipt, `transient/` lock/journal, and overrides live under `$XDG_CONFIG_HOME/devkit/` (`~/.config/devkit/`) or `~/.devkit/`?
- **Q2 (Per-host global projection paths)**: What exact `GLOBAL_NATIVE_DIRS` mapping should project global assets for Codex (`~/.codex/skills` vs `~/.agents/skills`, plus `~/.codex/agents`), Claude Code (`~/.claude/skills`, `~/.claude/agents`), and Antigravity (`~/.gemini/config/skills`, plus live verification of whether Antigravity discovers global subagents under `~/.gemini/config/agents/` or `~/.agents/agents/`)?
- **Q3 (Asset eligibility guard and foreign-file ownership)**: What exact `AdvisoryError` contract rejects project-coupled assets (`rule`, `workflow`, `gate`, `hook`, `seeded` documents, `AGENTS.md` guidance blocks, and skills with `context_prerequisite = true`) in global scope, and how should atomic file replacement (`CAP-DIST-sync-and-transactions`) handle pre-existing user-global symlinks (such as legacy links left by `../setup-scripts`) without touching unrelated `$HOME` skills?
- **Q4 (Global `Role contract:` header and `GLOBAL_SKILL_OVERLAP` notice)**: In `packages/devkit-dist/src/devkit_dist/features/distribution/services/bundles/subagents.py:188`, should globally projected subagents cite the resolved global managed contract path (e.g., `~/.config/devkit/managed/...`) or omit the header when outside a workspace, and how should `devkit sync` / `devkit status` read the user-global receipt to emit a non-blocking `GLOBAL_SKILL_OVERLAP` notice when both scopes deploy the same skill ID?

## 3. Proposed Design & Impact

Extend `devkit-dist` (`ARCH-05-4-distribution-components`, `CAP-DIST-sync-and-transactions`, `CAP-DIST-workspace-ownership`, `CAP-DIST-agent-projections`) with an isolated user-global installation mode:

- **Isolated state & receipt**: store global `config.toml`, `installation.json` receipt, `transient/` lock and write-ahead recovery journal, and optional overrides under a dedicated user-config root (e.g., `~/.config/devkit/`), completely separate from repository `.devkit/` discovery (`packages/devkit-dist/src/devkit_dist/features/host/services/project.py:10-17` stays strict for workspace-only commands).
- **Per-host global destinations (`GLOBAL_NATIVE_DIRS`)**: project independently per host (`codex`, `claude-code`, `antigravity`) under `$HOME` without collapsing Codex and Antigravity into a single directory.
- **Strict ownership & eligibility boundaries**:
  - Track only receipt-recorded skill directories and subagent files in `$HOME`; preserve unrelated user/marketplace skills, abort with `SYNC_CONFLICT` on unowned collisions at the same asset path, and cleanly prune retired global devkit assets on subsequent syncs.
  - Allow only standalone `skill` (`context_prerequisite = false`) and `subagent` assets (plus optional unprojected `document` assets referenced by global subagent `Role contract:` headers) in global scope; refuse `rule`, `workflow`, `gate`, `hook`, `seeded` documents, `AGENTS.md` guidance blocks, and context-requiring skills with a structured advisory.
- **Global `Role contract:` header rendering**: update `packages/devkit-dist/src/devkit_dist/features/distribution/services/bundles/subagents.py:188` so subagents projected at global scope cite an accessible global managed path (or omit `.devkit/managed/...` workspace paths that do not exist in non-`devkit` checkouts).
- **Cross-scope overlap mitigation (`GLOBAL_SKILL_OVERLAP`)**:
  - Because Claude Code prioritizes `Personal > Project` for skills and Codex can show duplicate entries in its `$` picker, `devkit sync` and `devkit status` compare the workspace receipt against the user-global receipt (when readable) and emit a non-blocking `GLOBAL_SKILL_OVERLAP` notice whenever both scopes deploy the same skill ID.
- **Verification**: keep `just test-dist` standalone without `devkit-agt`, and extend unit/integration tests in `packages/devkit-dist` plus `tests/e2e/smoke.sh` (using isolated temporary `HOME`) to verify transactional global sync, recovery, refusal of project-bound assets, `Role contract:` headers, and `GLOBAL_SKILL_OVERLAP` notices.

### Non-Goals

- Extracting `devkit-essential` bundles or retiring `devkit-catalog:maintenance` (owned by `PROP-essential-package`).
- Implementing `devkit-dispatch`, `devkit codex`, or `orchestrate-codex` (owned by `PROP-dispatch-package`).
- Modifying user-level host configuration, permissions, credentials, macOS Notification Center hooks, or `~/.gemini/GEMINI.md` (`CAP-DIST-agent-projections` host boundary stays intact).
- Projecting `AGENTS.md` guidance blocks, `seeded` document scaffolds, `rule`, `workflow`, `gate`, or `hook` assets into `$HOME`.

## 4. Lifecycle & Retirement Criteria
<!--
- Preliminary decisions: devkit spec proposal padr dist-global-scope "<title>" --summary "<Y-statement: For <context>, we <decision>, to <quality>, accepting <downside>.>" records a PADR in decisions/.
- Research: collect benchmarks and references in materials/ (created with its first file).
- On acceptance (plan-accept): devkit spec proposal accept-plan dist-global-scope --by user --mode accept_only, run from the base
  checkout, records gate:plan-accept and status: accepted and merges the Planning branch; an eligible draft may
  instead be accepted with devkit spec proposal accept dist-global-scope --by user --direct --note on the base, without Planning.
  Development starts with devkit spec proposal handoff dist-global-scope.
- On rejection: no worker runs and status: rejected is never written on the base. One base commit deletes this
  proposal and keeps what is still useful (the rejection ADR when the rejection is lasting, research, open feedback,
  the prerequisite disposition), with the user's decision and reason as a decision sentence in its message (no quote);
  then devkit worktree finish plan-dist-global-scope --discard deletes the Planning branch unmerged.
-->
