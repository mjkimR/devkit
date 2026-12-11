---
id: PROP-essential-dispatch-and-global-sync
title: Essential Bundles, Cross-Agent Dispatch, and Global Scope Sync
summary: "Extract devkit-essential subagents and core workflow skills, add user-global asset sync to devkit-dist, and absorb cross-agent Codex routing into devkit-dispatch so ../setup-scripts retires agentkit and skill copies."
status: draft                         # draft | reviewing | accepted
created_at: 2026-12-11
target_area: capabilities/distribution/
priority: high                        # critical | high | medium | low (estimated priority)
size: XL                              # advisory estimate, gates nothing: S | M | L | XL (dependent waves)
planning_effort: high                 # low | medium | high (hint for Planning)
dev_effort: high                      # low | medium | high (hint for Development)
boundaries:
  owns:
    - docs/architecture/
    - docs/capabilities/distribution/
    - docs/capabilities/documents/
    - docs/capabilities/delivery/
    - docs/development/reference/
    - guides/
    - packages/
    - packages/devkit-dist/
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
    - packages/devkit-viewer/
    - models/devkit-embed/
    - docs/decisions/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
workflow: sdd-proposal
---

# [PROP-essential-dispatch-and-global-sync] Essential Bundles, Cross-Agent Dispatch, and Global Scope Sync

## 1. Background & Hypothesis

Agent skills, generic subagents, and cross-agent CLI routing are currently split across `devkit` and `../setup-scripts`, creating duplicate checklists, inverted dependencies, and protocol collisions when personal workflows run inside `devkit`-managed repositories:

1. **Misplaced generic subagents and orchestration in `devkit-docs`**:
   - `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/bundle.toml:156-195` bundles the 5 generic development subagents (`role-worker`, `scout`, `reviewer`, `implementer`, `moonshot`) and the context-free `orchestration` skill alongside 11 Living Spec document rules (`bundle.toml:57-129`) and the always-loaded `devkit-contract` `pytest11` plugin (`packages/devkit-docs/pyproject.toml:42-45`, `CAP-DOCS-docs-bundle`).
   - As a result, opt-in `devkit-catalog` bundles (`design-explore`, `app-uiux-improve`; `packages/devkit-catalog/README.md:25-27`) and lightweight repositories wanting generic subagents without Living Spec governance must install and select `devkit-docs`.
   - Meanwhile, `spec-orchestrate`, `spec-delegate`, `planning-worker`, `development-worker`, and `adaptive-dev` hardcode `.devkit/managed/docs/skills/orchestration/SKILL.md` (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-orchestrate/SKILL.md:10`, `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/skills/adaptive-dev/SKILL.md:24`).
2. **Dual-repository skill and checklist drift between `devkit` and `../setup-scripts`**:
   - `../setup-scripts/modules/agents/skills/` maintains 9 global skills symlinked into `$HOME` (`~/.gemini/config/skills`, `~/.claude/skills`, `~/.codex/skills`) via `../setup-scripts/modules/agents/skills/install.sh:200-229`.
   - Splitting ownership across repositories has created redundant and drifting assets:
     - `../setup-scripts/modules/agents/skills/code-sweep/` (`SKILL.md:1-236`, plus 8 area references including `mcp-surface.md`, `docs-compress.md`, `docs-split.md`) overlaps and diverges from `devkit-catalog`'s `maintenance` (`sweep`) playbook (`packages/devkit-catalog/src/devkit_catalog/maintenance/bundle/playbooks/sweep/SKILL.md:1-130`, 5 area references, `CAP-DLV-maintenance-sweep`).
     - `../setup-scripts/modules/agents/skills/orchestrate/SKILL.md:1-26` duplicates `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/skills/orchestration/SKILL.md:1-19`.
     - `../setup-scripts/modules/agents/skills/research-req/` and `research-review/` are superseded by `devkit-catalog`'s `deep-research` bundle including cloud handoff (`packages/devkit-catalog/src/devkit_catalog/deep_research/bundle/skills/deep-research/references/cloud-handoff.md:1-78`, `CAP-DLV-deep-research`).
     - High-value standalone explicit skills (`decision-brief`, `review-triage`, `polish-skill`) live outside `devkit`'s `authoring` rules and bundle validation tests.
3. **Cross-agent CLI routing isolation and `orchestrate-codex` vs `devkit-spec` collisions**:
   - `../setup-scripts/tools/agentkit/src/agentkit/` holds 5,931 lines across 32 Python files (measured with `wc -l`):
     - **1,155 lines** are active cross-agent Codex headless routing (`codex/exec_stream.py` 890, `codex/client.py` 73, `commands/codexcmd.py` 189, `codex/__init__.py` 3).
     - **4,776 lines** are already superseded by `devkit` (`repoconfig.py` 493 + `commands/commitcmd.py` 525 = 1,018 superseded by `devkit gate`; `handoff/work.py` 331 + `handoff/runner.py` 334 + `handoff/tasks.py` 46 + `handoff/__init__.py` 13 = 724 superseded by `devkit-spec`/`devkit-adaptive`; `errors.py` 388 superseded by `devkit-advisory`/`devkit-cli`; `gitutil.py` 212 + `commands/gitcmd.py` 51 = 263; `scratch.py` 246 + `commands/scratch.py` 113 = 359), slated for retirement (`polish-doc` and headless `agy`: `handoff/polish.py` 619, `handoff/style.py` 212, `commands/handoff.py` 259, `agy/*` 474, `commands/agy.py` 80), human-only clipboard utilities (`devkit/*` 236), or CLI glue (`cli.py` 84, `ui.py` 46, `__init__.py` 9, `commands/__init__.py` 5).
   - Because `orchestrate-codex` (`../setup-scripts/modules/agents/skills/orchestrate-codex/SKILL.md:57-86`) is unaware of `.devkit/`, running it on a `devkit-spec` repository causes four direct conflicts:
     - **Host ownership clash**: invoking `/orchestrate-codex` with `/spec-orchestrate` tells Antigravity both to delegate everything to Codex (`orchestrate-codex/SKILL.md:57-86`) and to act as SDD Host spawning `git-operator` and `development-worker` (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-orchestrate/SKILL.md:19-26`), while `development-worker` is `unverified` and lacks subagent-spawning tools on Antigravity (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/development-worker.md:19-22,40-42`).
     - **Git commit policy clash**: `orchestrate-codex` defaults to `"Do not commit, push, or publish"` (`orchestrate-codex/SKILL.md:66-68`), whereas `devkit-spec` requires local commits on activity branches (`plan-<slug>`, `dev-<slug>`) for units, pre-review code, and envelopes (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/SKILL.md.jinja:49-50`, `development-worker.md:48-50`).
     - **Codex sandbox vs sibling worktree path clash**: `devkit worktree start <branch>` places task worktrees outside the base checkout at `<parent of base>/<base name>-wt-<branch>` (`CAP-WT-task-worktrees`), so `agentkit codex run --cd <repo> --sandbox workspace-write` blocks Codex from creating or writing inside sibling task worktrees.
     - **Brief prefix and duplicate review overhead**: starting the lead prompt with `$orchestrate` can bypass `$spec`, or else `orchestrate-codex` repeats its technical review plus Antigravity acceptance + read-only `luna` probe (`../setup-scripts/modules/agents/skills/orchestrate-codex/references/acceptance.md:38-64`) on top of completed SDD `code-reviewer` and `reconcile-reviewer` envelopes (`CAP-DLV-delivery-workflows`).
4. **Workspace-only distribution boundary in `devkit-dist`**:
   - `devkit-dist` requires a workspace `.devkit/` directory (`packages/devkit-dist/src/devkit_dist/features/host/services/project.py:10-17`) and projects only to repository-relative `NATIVE_DIRS` (`packages/devkit-dist/src/devkit_dist/features/distribution/models/settings.py:8-12`, `CAP-DIST-agent-projections`), providing no receipt-tracked user-global (`$HOME`) distribution for standalone skills and subagents in non-`devkit` repositories.

**Hypothesis**: Extracting generic subagents and explicit core workflow skills into a zero-dependency `packages/devkit-essential` package, adding a receipt-tracked user-global distribution scope (and global `devkit` CLI tool packaging) to `packages/devkit-dist`, and absorbing cross-agent Codex execution routing plus a `.devkit`-aware `orchestrate-codex` bundle into `packages/devkit-dispatch`—while retiring `polish-doc` and `../setup-scripts/tools/agentkit` and leaving `../setup-scripts` to machine bootstrap, human-only clipboard helpers, and global `devkit` skill mapping—will unify all agent assets and CLI routing inside `devkit` without compromising project-local reproducibility or `just test-dist` isolation.

## 2. Technical Spike Questions

- **Q1 (`devkit-essential` bundle layout, presets, and `auto_select`)**: Separating `essential:subagents` (`auto_select = true` in workspaces: the 5 generic subagents plus an unprojected `kind = "document"` base orchestration stance file under `.devkit/managed/essential/` so `requires_context` stays `false`, adding zero `AGENTS.md` lines and zero subagent multiplier cost while keeping SDD/adaptive managed-path reads intact in CI/cloud clones) from `essential:skills` (`orchestrate`, `decision-brief`, `code-sweep`, `review-triage`, `polish-skill`; opt-in and installed at user-global scope by default to avoid projecting duplicate skill names locally) keeps both scopes clean. What exact preset slugs (`subagents`, `skills`, `all`) and managed document path should be standardized?
- **Q2 (Unifying `code-sweep` and retiring `devkit-catalog:maintenance`)**: What exact mode-selection and guard contract allows `essential:code-sweep` to serve both standalone non-`devkit` checkouts (`audit` and direct `apply` across MCP surface, CLI surface, code cleanup, performance, tests, and docs drift/compress/split) and `.devkit/` workspaces (skipping `.devkit/managed/` and projected files, using `devkit rules check` / `devkit docs` when installed, and routing agreed findings into `/spec` under `sdd`), and should `devkit-dist` emit a deprecation notice when an existing `.devkit/config.toml` still selects the retired `maintenance` bundle (`CAP-DLV-maintenance-sweep`)?
- **Q3 (`devkit-dist` user-global CLI grammar, state root, and asset-eligibility rules)**: Should user-global sync use a dedicated `devkit global ...` subcommand group or a `--global` (`-g`) mode on `sync`/`add`/`remove`/`status`/`override`; should global config, receipt, lock, and journal live under `$XDG_CONFIG_HOME/devkit/` (`~/.config/devkit/`) or `~/.devkit/`; and what exact `AdvisoryError` contract rejects project-coupled asset kinds (`rule`, `workflow`, `gate`, `hook`, `seeded` documents, `AGENTS.md` guidance blocks, and skills with `context_prerequisite = true`) in global scope?
- **Q4 (Global host projection paths, precedence asymmetry, and subagent availability across hosts)**: How should global native projections map per host (`~/.codex/skills` vs `~/.agents/skills` + `~/.codex/agents`, `~/.claude/skills` + `~/.claude/agents`, `~/.gemini/config/skills` + verified Antigravity global subagent discovery behavior, contrasting with workspace `.agents/agents/` in `CAP-DIST-agent-projections`), and should `devkit-catalog` skills (`design-explore`, `app-uiux-improve`; `CAP-DLV-design-exploration`, `CAP-DLV-uiux-improvement`) allow a host general-subagent fallback when `role-worker` is absent in a non-`devkit` or Antigravity global session?
- **Q5 (`devkit-dispatch` plugin discovery across global `uv tool` and project `.venv`)**: When `devkit` is installed globally as a `uv tool` (with `devkit-dispatch` mounted via `devkit.commands`, `ARCH-05-3-command-plugins`) while a consumer repository's `.venv` installs only `devkit-agt`/`devkit-spec`, how should `devkit-dist` and `orchestrate-codex` prevent `.venv` shadowing when invoking `devkit codex ...` (e.g., an optional plugin-availability hint in `packages/devkit-dist/src/devkit_dist/cli.py` analogous to `HARNESS_COMMANDS`, bare `devkit` vs `uv tool run` guidance, or optional project inclusion)?
- **Q6 (`orchestrate-codex` `.devkit`-aware SDD and task-worktree protocol)**: When `orchestrate-codex` targets a workspace containing `.devkit/config.toml`, what exact rules govern (a) dispatching Codex Lead (Astra) directly as `$spec` / `$spec-next` (`sdd`) or `$adaptive-dev` (`adaptive-dev`) without running `/spec-orchestrate` in Antigravity, (b) allowing local activity-branch and envelope commits while pausing at human approval gates (`plan-intent`, `plan-accept`, `dev-integration`), (c) choosing `--no-worktree` in-place branches versus Host-prepared sibling worktrees (`<parent>/<base>-wt-<branch>`, `CAP-WT-task-worktrees`) so Codex's `--cd` sandbox never blocks writes, and (d) accepting SDD `code-reviewer`/`reconcile-reviewer` envelopes without redundant review probes?
- **Q7 (Cross-repository cutover sequence with `../setup-scripts` and workbench)**: What staged migration keeps `../setup-scripts` (`../setup-scripts/modules/agents/skills/install.sh`, preserving standalone human clipboard helpers from `../setup-scripts/tools/agentkit/src/agentkit/devkit/`, removing `../setup-scripts/tools/agentkit/` and `../setup-scripts/modules/agents/skills/*/`) and workbench (`../../config/cli-tools.yaml`) operational at every intermediate step?

## 3. Proposed Design & Impact

### 1. New Content Package: `packages/devkit-essential`

Create `packages/devkit-essential` (`devkit_essential`) as a pure content package (`dependencies = []`, matching `CAP-DIST-content-packages` and `packages/devkit-catalog/pyproject.toml:7`) so it installs cleanly alongside `devkit-dist` alone (`just test-dist` stays independent of `devkit-agt`).

- **Dependency integration**: Add `devkit-essential` (pinned by release inventory, `ARCH-07-deployment`) to `packages/devkit-docs/pyproject.toml` runtime `dependencies` and `[tool.uv.sources]`, so `devkit-docs`, `devkit-spec`, and `devkit-adaptive` transitively ship `devkit-essential` without requiring manual consumer edits.
- **Preset scope split (`subagents` vs `skills` / `all`)**:
  - `subagents` (`auto_select = true`): ships the 5 generic subagents plus an unprojected `kind = "document"` copy of the base orchestration stance under `.devkit/managed/essential/` (keeping `requires_context` `false` and adding zero `AGENTS.md` lines, so SDD/adaptive managed-path reads continue working in CI and cloud clones without projecting a duplicate `/orchestrate` skill into every repository).
  - `skills` (opt-in, not auto-selected in projects; installed at `--global` scope by default): ships the 5 user-invocable skills below (`all` selects both `subagents` and `skills` for global convenience).
- **Subagent caller guidance (Option C + Option D; zero `AGENTS.md` multiplier cost and no separate guide skill)**:
  - *Avoid `AGENTS.md` injection and separate guide skills*: adding rules to `AGENTS.md` multiplies token cost across every spawned subagent (`omitClaudeMd: true` on Claude Code `moonshot` being the sole exception), while referencing a separate guide skill from subagent bodies fires after the caller has already written the spawn brief and referencing it from `description` adds a tool-call round trip to every routine spawn.
  - *Caller contract in subagent `description` (Option C)*: enrich each generic subagent's `description` (`<title>. <description>`, the only text a parent sees before spawning) with concise selection and mandatory brief requirements (`implementer`: leaf edits with assigned write paths and verification command, no re-delegation; `role-worker`: role-file absolute path or multi-step delegation/web access; `moonshot`: omit repository paths, existing code, and rules; `scout` / `reviewer`: read-only scope and evidence criteria).
  - *Roster & boundary verification in `essential:orchestrate` (Option D)*: expand `orchestrate/SKILL.md` with a concise 15–20 line subagent roster and caller verification rules (disjoint write scopes, before/after `git status`/`diff` checks on `emulated`/`unverified` hosts, passing absolute role-file paths to `role-worker`, and falling back to native host subagents when generic subagents are absent).
- **Generic subagents extracted from `devkit-docs`** (`packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/subagents/`):
  - Move `role-worker`, `scout`, `reviewer`, `implementer`, and `moonshot` to `packages/devkit-essential/src/devkit_essential/bundles/essential/bundle/subagents/`.
  - Keep `doc-writer` (`roles/doc-writer.md`), document instructions, templates, and Living Spec rules in `devkit-docs`.
  - Update subagent references and managed paths across `devkit-docs`, `devkit-spec`, `devkit-adaptive`, and `devkit-catalog` (e.g., `docs:scout` -> `essential:scout`, `.devkit/managed/docs/skills/orchestration/SKILL.md` -> `.devkit/managed/essential/orchestrate.md` or the agreed managed path from `Q1`).
- **Core explicit skills (`invocation = "user"`, `context_prerequisite = false`)**:
  - `orchestrate`: unifies `../setup-scripts/modules/agents/skills/orchestrate/SKILL.md`, the nested-agent boundary rules of `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/skills/orchestration/SKILL.md:8-11`, and the Option D subagent roster above, serving explicit `/orchestrate` / `$orchestrate` user sessions (with the unprojected `kind = "document"` copy serving SDD/adaptive managed-file reads).
  - `decision-brief`: absorbed from `../setup-scripts/modules/agents/skills/decision-brief/` (`SKILL.md`, `roles/challenger.md`).
  - `code-sweep`: unifies `../setup-scripts/modules/agents/skills/code-sweep/` (`SKILL.md` + 8 area references: `mcp-surface`, `cli-surface`, `code-cleanup`, `performance`, `tests`, `docs-drift`, `docs-compress`, `docs-split`) with `packages/devkit-catalog/src/devkit_catalog/maintenance/bundle/playbooks/sweep/` (`CAP-DLV-maintenance-sweep`). Detects `.devkit/` to protect receipt-owned `.devkit/managed/` and projections, run `devkit rules check` / `devkit docs` checks when present, and route agreed findings through `/spec` under `sdd`, while retaining standalone `audit` and direct `apply` modes outside `devkit`.
  - `review-triage`: absorbed from `../setup-scripts/modules/agents/skills/review-triage/SKILL.md`.
  - `polish-skill`: absorbed from `../setup-scripts/modules/agents/skills/polish-skill/` (`SKILL.md`, `roles/critic.md`, `references/router-split.md`, `references/behavior-check.md`, `references/review-checklist.md`), replacing `agentkit scratch path polish-skill` (`../setup-scripts/modules/agents/skills/polish-skill/SKILL.md:40-42`) with `mktemp -d` and honoring project-local `authoring` bundle rules when installed.

### 2. `packages/devkit-catalog` Alignment

- Retire the `maintenance` bundle from `packages/devkit-catalog/` (consolidated into `essential:code-sweep`), updating `packages/devkit-catalog/pyproject.toml`, `packages/devkit-catalog/README.md`, `CAP-DLV-maintenance-sweep`, and `guides/install/bundle-recommendations.md`.
- Retain opt-in specialized bundles (`deep-research` with `/deep-research` and `/discovery`, `design-explore`, `app-uiux-improve`, `response-style`, `command-design`, `cli-tool`).
- Repoint `design-explore` and `app-uiux-improve` delegation references from `docs`'s `role-worker` to `essential`'s `role-worker` (with spike `Q4` settling standalone fallback when `role-worker` is not projected).

### 3. `packages/devkit-dist`: User-Global Scope & Global CLI Packaging

Extend `devkit-dist` (`ARCH-05-4-distribution-components`, `CAP-DIST-sync-and-transactions`, `CAP-DIST-workspace-ownership`, `CAP-DIST-agent-projections`) with an isolated user-global installation mode alongside workspace sync:

- **Isolated state & receipt**: store global selection, `installation.json` receipt, file lock, write-ahead journal, and optional overrides under a dedicated user-config root (e.g., `~/.config/devkit/`), completely separate from any repository's `.devkit/` (`packages/devkit-dist/src/devkit_dist/features/host/services/project.py:10-17` stays strict for workspace-only commands).
- **Per-host global destinations (`GLOBAL_NATIVE_DIRS`)**: map Codex (`~/.codex/skills`, `~/.codex/agents`), Claude Code (`~/.claude/skills`, `~/.claude/agents`), and Antigravity (`~/.gemini/config/skills`, plus spike-`Q4`-verified Antigravity global subagent directory) independently, replacing the workspace-shared `.agents/skills` assumption (`packages/devkit-dist/src/devkit_dist/features/distribution/models/settings.py:8-12`) in global mode.
- **Strict ownership & eligibility boundaries**:
  - Track only receipt-recorded skill directories and subagent files in `$HOME`, preserving unrelated user/marketplace skills and aborting with `SYNC_CONFLICT` if an unowned destination already exists.
  - Project only standalone `skill` (`context_prerequisite = false`) and `subagent` assets in global scope; refuse `rule`, `workflow`, `gate`, `hook`, `seeded` documents, `AGENTS.md` guidance blocks, and context-requiring skills with a clear advisory.
- **Global `Role contract:` header rendering**: update `packages/devkit-dist/src/devkit_dist/features/distribution/services/bundles/subagents.py:188` so subagents projected in user-global scope cite the global managed contract path (e.g., `~/.config/devkit/managed/...`) or omit workspace-relative `.devkit/managed/...` paths that do not exist in non-`devkit` checkouts.
- **Cross-host precedence asymmetry & overlap mitigation**:
  - *Subagents (`Local > Global`)*: Claude Code (`.claude/agents/` > `~/.claude/agents/`) and Codex (`.codex/agents/` > `~/.codex/agents/`) prioritize project subagents over user-global ones, so dual-scope subagent installation preserves project `[subagents]` model levels and `devkit override` customizations.
  - *Skills (asymmetric across hosts)*: Antigravity prioritizes workspace (`.agents/skills/` > `~/.gemini/config/skills/`), Codex executes repository-local over user-global but can show duplicate entries in the `$` picker UI when both scopes deploy the same skill, and Claude Code prioritizes `Personal (~/.claude/skills/) > Project (.claude/skills/)`, which shadows project-local skill copies and overrides.
  - *Mitigation*: keep general explicit skills global-only by default (`essential:skills` omitted from project auto-selection) and have `devkit sync` and `devkit status` compare the workspace receipt against the user-global receipt to emit a non-blocking `GLOBAL_SKILL_OVERLAP` notice whenever both scopes project the same skill ID.
- **Global CLI tool packaging**: add a release installation variant in `scripts/releases/install.py` and `tests/e2e/smoke.sh` that installs `devkit-dist` as the sole `devkit` console script (`ARCH-05-3-command-plugins`) with `devkit-agt`, `devkit-essential`, `devkit-catalog`, and `devkit-dispatch`.

### 4. New Plugin Package: `packages/devkit-dispatch`

Create `packages/devkit-dispatch` (`devkit_dispatch`) depending on `click`, `devkit-core`, `devkit-cli`, `devkit-advisory`, and `devkit-dist` at exact release-inventory versions (`ARCH-05-1-containers`, `ARCH-07-deployment`):

- **CLI plugin (`devkit.commands`: `codex`)**: port and refactor the ~1,155-line Codex headless streaming runner (`../setup-scripts/tools/agentkit/src/agentkit/codex/` + `../setup-scripts/tools/agentkit/src/agentkit/commands/codexcmd.py`) into feature layers (`cli`, `usecases`, `services`, `repositories`, `models` per `ARCH-05-2-components` and `CAP-CLI-agent-cli-toolkit`):
  - `devkit codex run`, `devkit codex resume`, `devkit codex status`, `devkit codex fingerprint`
  - Works in any workspace passed via `--cd` without requiring `.devkit/`, implementing `DISPATCH_*` / `CODEX_*` `AdvisoryError` codes, `--format text|json`, `~/.codex/models_cache.json` family alias resolution (`astra`, `luna`, `terra`, `sol`), effort validation, external live-writer locks, local run status snapshots, and staging-independent workspace fingerprinting.
- **Bundled skill (`devkit.bundles`: `orchestrate-codex`)**: absorb `../setup-scripts/modules/agents/skills/orchestrate-codex/` (`SKILL.md`, `references/{acceptance,continue,moonshot}.md`) with dual-mode behavior:
  - **`.devkit/` Workspace Mode** (detected via `.devkit/config.toml` / `devkit config show`): Antigravity (Neon) handles user alignment and human approval gates (`plan-intent`, `plan-accept`, `dev-integration`) without loading `/spec-orchestrate`, while Codex Lead (Astra) acts as the `$spec` / `$spec-next` (`sdd`) or `$adaptive-dev` (`adaptive-dev`) Host; allows required local activity-branch and envelope commits while blocking `push`/PR merge unless explicitly authorized; coordinates `--no-worktree` checkouts or pre-started sibling task worktrees (`CAP-WT-task-worktrees`) so `--cd` matches the writable worktree; and validates SDD review/reconcile envelopes + `devkit rules check` rather than re-running redundant review probes.
  - **Standalone Mode** (no `.devkit/`): preserves `$orchestrate` lead dispatch, `"Do not commit, push, or publish"` default, and Neon + `luna` read-only acceptance verification.

### 5. Retirements & `../setup-scripts` / Workbench Cutover

- **Retired (not ported to `devkit`)**:
  - `polish-doc` (`../setup-scripts/modules/agents/skills/polish-doc/`) and headless `agy` copyediting (`../setup-scripts/tools/agentkit/src/agentkit/agy/`, `handoff/{polish,style}.py`, `commands/{agy,handoff}.py`).
  - Legacy `agentkit` subsystems (`repoconfig.py`, `commands/commitcmd.py`, `handoff/{work,runner,tasks}.py`, `gitutil.py`, `commands/gitcmd.py`, `scratch.py`, `commands/scratch.py`, `errors.py`).
  - Superseded `../setup-scripts` skills (`orchestrate`, `research-req`, `research-review`).
- **Retained in `../setup-scripts` and workbench**:
  - Human-chat diff/prompt clipboard utilities (`copy-diff`, `prompt` from `../setup-scripts/tools/agentkit/src/agentkit/devkit/`) remain in `../setup-scripts` as a standalone non-agent tool, completely independent of `devkit`.
  - `../setup-scripts` keeps OS/terminal/IDE/host configuration (`modules/terminal/`, `modules/terminal-addons/`, `modules/ide/`, `modules/agents/{instructions,permissions,hooks}`), updates `../setup-scripts/modules/agents/skills/install.sh` to install the global `devkit` `uv tool` and invoke `devkit` global bundle sync, and deletes `../setup-scripts/tools/agentkit/` and `../setup-scripts/modules/agents/skills/*/`.
  - Workbench `../../config/cli-tools.yaml` switches from `setup-scripts/tools/agentkit` to `devkit/packages/devkit-dist` with `--with-editable` workspace packages (`devkit-agt`, `devkit-essential`, `devkit-catalog`, `devkit-dispatch`, etc.).

### 6. Delivery Waves & Scope Structure

Because this migration spans new workspace packages, distribution semantics, plugin commands, and cross-repository cutover, Planning may either keep it as a single 4-wave `XL` spec or decompose it in Backlog into sequenced child proposals under a dedicated milestone:

1. **Wave 1 (`devkit-essential` & bundle unification)**: add `packages/devkit-essential`, rewire `devkit-docs`/`devkit-spec`/`devkit-adaptive`/`devkit-catalog`, unify `code-sweep` + retire `maintenance`, and update Living Spec + tests.
2. **Wave 2 (`devkit-dist` user-global scope)**: implement global receipt, `GLOBAL_NATIVE_DIRS`, asset-kind guards, and global CLI packaging in `packages/devkit-dist` + `just test-dist` / smoke tests.
3. **Wave 3 (`devkit-dispatch` & `.devkit`-aware `orchestrate-codex`)**: implement `packages/devkit-dispatch` (`devkit codex ...` CLI + `orchestrate-codex` bundle with SDD/adaptive-dev and worktree coordination).
4. **Wave 4 (Release wiring & `../setup-scripts` / workbench cutover)**: update `scripts/releases/`, `scripts/_lib.sh`, `tests/e2e/smoke.sh`, architecture/capability docs, and execute external `../setup-scripts` + `../../config/cli-tools.yaml` cleanup.

### 7. Non-Goals

- Changing user-level host configuration, permissions, credentials, macOS Notification Center hooks, or `~/.gemini/GEMINI.md` from `devkit-dist` (`CAP-DIST-agent-projections` host boundary stays intact).
- Projecting `AGENTS.md` guidance blocks, `seeded` document scaffolds, `rule`, `workflow`, `gate`, or `hook` assets into `$HOME`.
- Porting `polish-doc`, headless `agy` adapters, or human clipboard diff/prompt helpers into `devkit`.

## 4. Lifecycle & Retirement Criteria
<!--
- Preliminary decisions: devkit spec proposal padr essential-dispatch-and-global-sync "<title>" --summary "<Y-statement: For <context>, we <decision>, to <quality>, accepting <downside>.>" records a PADR in decisions/.
- Research: collect benchmarks and references in materials/ (created with its first file).
- On acceptance (plan-accept): devkit spec proposal accept-plan essential-dispatch-and-global-sync --by user --mode accept_only, run from the base
  checkout, records gate:plan-accept and status: accepted and merges the Planning branch; an eligible draft may
  instead be accepted with devkit spec proposal accept essential-dispatch-and-global-sync --by user --direct --note on the base, without Planning.
  Development starts with devkit spec proposal handoff essential-dispatch-and-global-sync.
- On rejection: no worker runs and status: rejected is never written on the base. One base commit deletes this
  proposal and keeps what is still useful (the rejection ADR when the rejection is lasting, research, open feedback,
  the prerequisite disposition), with the user's decision and reason as a decision sentence in its message (no quote);
  then devkit worktree finish plan-essential-dispatch-and-global-sync --discard deletes the Planning branch unmerged.
-->
