---
id: PROP-dispatch-package
title: Cross-Agent Codex Dispatch Package and Global Tool Cutover Readiness
summary: "Add devkit-dispatch with the devkit codex streaming CLI plugin, a .devkit-aware orchestrate-codex bundle, and global uv tool release closures enabling ../setup-scripts agentkit retirement."
status: draft                         # draft | reviewing | accepted
created_at: 2026-12-11
target_area: capabilities/delivery/
priority: high                        # critical | high | medium | low
size: M                               # advisory estimate, gates nothing: S | M | L | XL (dependent waves)
planning_effort: high                 # low | medium | high (hint for Planning)
dev_effort: high                      # low | medium | high (hint for Development)
milestone: MS-agent-asset-consolidation
depends_on: [PROP-essential-package, SPEC-dist-global-scope]
boundaries:
  owns:
    - docs/architecture/
    - docs/capabilities/delivery/
    - docs/capabilities/distribution/
    - docs/development/reference/
    - guides/
    - packages/
    - packages/devkit-dist/
    - scripts/
    - tests/e2e/
    - pyproject.toml
    - README.md
  excludes:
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

# [PROP-dispatch-package] Cross-Agent Codex Dispatch Package and Global Tool Cutover Readiness

## 1. Background & Hypothesis

Cross-agent orchestration between Antigravity (Gemini) and Codex CLI currently lives in `../setup-scripts` (`tools/agentkit` and `modules/agents/skills/orchestrate-codex`), isolated from `devkit` governance and worktrees:

1. **`../setup-scripts/tools/agentkit/src/agentkit/` inventory (5,931 lines across 32 Python files, `wc -l`)**:
   - **1,155 lines** are active cross-agent Codex headless routing (`codex/exec_stream.py` 890, `codex/client.py` 73, `commands/codexcmd.py` 189, `codex/__init__.py` 3): family alias resolution (`astra`, `luna`, `terra`, `sol`) via `~/.codex/models_cache.json`, effort validation, JSONL stream filtering, external live-writer locks, local status snapshots, and staging-independent workspace fingerprinting.
   - **4,776 lines** are already superseded by `devkit` (`repoconfig.py` 493 + `commands/commitcmd.py` 525 = 1,018 superseded by `devkit gate`; `handoff/work.py` 331 + `handoff/runner.py` 334 + `handoff/tasks.py` 46 + `handoff/__init__.py` 13 = 724 superseded by `devkit-spec`/`devkit-adaptive`; `errors.py` 388 superseded by `devkit-advisory`/`devkit-cli`; `gitutil.py` 212 + `commands/gitcmd.py` 51 = 263; `scratch.py` 246 + `commands/scratch.py` 113 = 359), slated for retirement (`polish-doc` and headless `agy`: `handoff/polish.py` 619, `handoff/style.py` 212, `commands/handoff.py` 259, `agy/*` 474, `commands/agy.py` 80), non-agent human clipboard utilities (`devkit/*` 236), or CLI glue (`cli.py` 84, `ui.py` 46, `__init__.py` 9, `commands/__init__.py` 5).
2. **Protocol collisions between `orchestrate-codex` and `devkit-spec`**:
   - Because `../setup-scripts/modules/agents/skills/orchestrate-codex/SKILL.md:57-86` is unaware of `.devkit/`, running it on a `devkit-spec` repository breaks in four ways:
     1. **Host ownership clash**: invoking `/orchestrate-codex` alongside `/spec-orchestrate` tells Antigravity both to delegate everything to Codex (`orchestrate-codex/SKILL.md:57-86`) and to act as SDD Host spawning `git-operator` and `development-worker` (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-orchestrate/SKILL.md:19-26`), while `development-worker` is `unverified` and lacks subagent-spawning tools on Antigravity (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/development-worker.md:19-22,40-42`).
     2. **Git commit policy clash**: `orchestrate-codex` defaults to `"Do not commit, push, or publish"` (`orchestrate-codex/SKILL.md:66-68`), whereas `devkit-spec` requires local commits on activity branches (`plan-<slug>`, `dev-<slug>`) for units, pre-review code, and envelopes (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/SKILL.md.jinja:49-50`, `development-worker.md:48-50`).
     3. **Codex sandbox vs sibling worktree path clash**: `devkit worktree start <branch>` places task worktrees outside the base checkout at `<parent of base>/<base name>-wt-<branch>` (`CAP-WT-task-worktrees`), so `agentkit codex run --cd <repo> --sandbox workspace-write` blocks Codex from creating or writing inside sibling task worktrees.
     4. **Brief prefix and duplicate review overhead**: starting the lead prompt with `$orchestrate` can bypass `$spec`, or else `orchestrate-codex` runs its own technical review plus Antigravity acceptance + read-only `luna` probe (`../setup-scripts/modules/agents/skills/orchestrate-codex/references/acceptance.md:38-64`) on top of completed SDD `code-reviewer` and `reconcile-reviewer` envelopes (`CAP-DLV-delivery-workflows`).

**Hypothesis**: Absorbing the 1,155-line Codex streaming runner into a new `packages/devkit-dispatch` plugin (`devkit codex ...`) alongside a dual-mode `.devkit`-aware `orchestrate-codex` bundle—and adding a full global `uv tool` release closure—will eliminate all four SDD/worktree conflicts and allow `../setup-scripts` and `../../config/cli-tools.yaml` to retire `agentkit` cleanly in a post-merge external cutover.

## 2. Technical Spike Questions

- **Q1 (Preventing `.venv` plugin shadowing for global `devkit codex`)**: When `devkit` is installed globally as a `uv tool` (with `devkit-dispatch` mounted via `devkit.commands`, `ARCH-05-3-command-plugins`) while a consumer repository's `.venv` installs only `devkit-agt`/`devkit-spec`, how should `devkit-dist` and `orchestrate-codex` avoid `.venv` shadowing when invoking `devkit codex ...` (e.g., an optional known-command hint in `packages/devkit-dist/src/devkit_dist/cli.py` alongside `HARNESS_COMMANDS` vs explicit bare `devkit` / `uv tool run` invocation rules)?
- **Q2 (`.devkit/` workspace mode rules in `orchestrate-codex`)**: When `--cd` contains `.devkit/config.toml`, what exact brief and verification rules keep Antigravity (Neon) at user alignment and human approval gates (`plan-intent`, `plan-accept`, `dev-integration`) while Codex Lead (Astra) runs `$spec`/`$spec-next` (`sdd`) or `$adaptive-dev` (`adaptive-dev`), allowing required local branch/envelope commits without `push`/merge and relying on SDD `code-reviewer`/`reconcile-reviewer` envelopes plus `devkit rules check` instead of duplicate acceptance probes?
- **Q3 (Task worktree `--cd` sandbox alignment)**: How should `orchestrate-codex` choose between `--no-worktree` in-place branches (`--cd <repo>`) and Host-prepared sibling task worktrees (`<parent>/<base>-wt-<branch>`, `CAP-WT-task-worktrees`) launched directly with `--cd <worktree>` and verified via `devkit codex fingerprint`?
- **Q4 (Global `uv tool` closure and external cutover contract)**: What exact variant definition in `scripts/releases/install.py` (`ARCH-07-deployment`) installs `devkit-dist` with `devkit-agt`, `devkit-essential`, `devkit-catalog`, and `devkit-dispatch` as one `uv tool`, and what staged cutover checklist governs the post-merge external updates to `../setup-scripts` and `../../config/cli-tools.yaml`?

## 3. Proposed Design & Impact

### 1. New Plugin Package: `packages/devkit-dispatch`

Create `packages/devkit-dispatch` (`devkit_dispatch`) depending on `click`, `devkit-core`, `devkit-cli`, `devkit-advisory`, and `devkit-dist` at exact release-inventory versions (`ARCH-05-1-containers`, `ARCH-07-deployment`):

- **CLI plugin (`devkit.commands`: `codex`)**: refactor `../setup-scripts/tools/agentkit/src/agentkit/codex/` and `../setup-scripts/tools/agentkit/src/agentkit/commands/codexcmd.py` into feature layers (`cli`, `usecases`, `services`, `repositories`, `models` per `ARCH-05-2-components`, `CAP-CLI-agent-cli-toolkit`, `CAP-ADV-agent-advisory-protocol`):
  - `devkit codex run`, `devkit codex resume`, `devkit codex status`, `devkit codex fingerprint`
  - Works in any `--cd` workspace without requiring `.devkit/`, implementing `DISPATCH_*` / `CODEX_*` `AdvisoryError` codes, `--format text|json`, `~/.codex/models_cache.json` family alias resolution (`astra`, `luna`, `terra`, `sol`), effort validation, external live-writer locks, local run status snapshots, and staging-independent workspace fingerprinting.
- **Bundled skill (`devkit.bundles`: `orchestrate-codex`)**: absorb `../setup-scripts/modules/agents/skills/orchestrate-codex/` (`SKILL.md`, `references/{acceptance,continue,moonshot}.md`) with dual-mode behavior:
  - **`.devkit/` Workspace Mode**: detects `.devkit/config.toml` (`devkit config show`); Antigravity (Neon) stays off `/spec-orchestrate` and owns user alignment plus human approval gates (`plan-intent`, `plan-accept`, `dev-integration`), while Codex Lead (Astra) acts as `$spec`/`$spec-next` (`sdd`) or `$adaptive-dev` (`adaptive-dev`) Host; allows required local branch and envelope commits while blocking `push`/PR merge unless explicitly authorized; coordinates `--no-worktree` checkouts or Host-started sibling worktrees (`CAP-WT-task-worktrees`) so `--cd` points to the writable checkout; and validates SDD review/reconcile envelopes + `devkit rules check` rather than running duplicate review probes.
  - **Standalone Mode** (no `.devkit/`): retains `$orchestrate` lead dispatch—relying on `essential:orchestrate`'s built-in scouting, disjoint implementation, and `roles/code-reviewer.md` verification loop so `orchestrate-codex` no longer duplicates internal technical-review instructions in its lead brief—while keeping `"Do not commit, push, or publish"` default and Neon + `luna` read-only acceptance verification.

### 2. Release Closure, Smoke Tests, and Documentation

- Update `pyproject.toml`, `scripts/_lib.sh`, `scripts/releases/install.py`, `tests/e2e/smoke.sh`, `ARCH-05-1-containers`, `ARCH-05-3-command-plugins`, and `README.md` so `devkit-dispatch` builds, tests, and installs cleanly in the global `uv tool` closure alongside `devkit-dist`, `devkit-agt`, `devkit-essential`, and `devkit-catalog`.

### 3. Post-Merge External Cutover Plan (Executed Outside `devkit` SDD Workers)

Once `MS-agent-asset-consolidation`'s three `devkit` proposals land on `main`, execute the external repository cleanup directly in `../setup-scripts` and workbench:

- **`../setup-scripts`**:
  - Retire `polish-doc` (`../setup-scripts/modules/agents/skills/polish-doc/`), headless `agy` (`agy/`, `handoff/{polish,style}.py`, `commands/{agy,handoff}.py`), legacy `agentkit` subsystems (`repoconfig.py`, `commands/commitcmd.py`, `handoff/{work,runner,tasks}.py`, `gitutil.py`, `commands/gitcmd.py`, `scratch.py`, `commands/scratch.py`, `errors.py`), and `../setup-scripts/modules/agents/skills/*/`.
  - Keep human-chat diff/prompt clipboard utilities (`copy-diff`, `prompt` from `../setup-scripts/tools/agentkit/src/agentkit/devkit/`) inside `../setup-scripts` as an independent non-agent utility completely decoupled from `devkit`.
  - Keep OS/terminal/IDE/host configuration (`modules/terminal/`, `modules/terminal-addons/`, `modules/ide/`, `modules/agents/{instructions,permissions,hooks}`) and convert `../setup-scripts/modules/agents/skills/install.sh` into a thin wrapper that installs the global `devkit` `uv tool` and invokes `devkit` global bundle sync (`SPEC-dist-global-scope`).
- **Workbench (`../../config/cli-tools.yaml`)**:
  - Replace the `setup-scripts/tools/agentkit` entry with `devkit/packages/devkit-dist` and `--with-editable` plugins (`devkit-agt`, `devkit-essential`, `devkit-catalog`, `devkit-dispatch`, etc.).

### Non-Goals

- Extracting `devkit-essential` bundles (owned by `PROP-essential-package`) or implementing user-global `$HOME` distribution in `devkit-dist` (owned by `SPEC-dist-global-scope`).
- Modifying `../setup-scripts` or `../../config/cli-tools.yaml` inside a `devkit` Development worker turn.
- Porting `polish-doc`, headless `agy`, legacy `agentkit` commit/handoff/scratch subsystems, or human clipboard helpers (`copy-diff`, `prompt`) into `devkit`.

## 4. Lifecycle & Retirement Criteria
<!--
- Preliminary decisions: devkit spec proposal padr dispatch-package "<title>" --summary "<Y-statement: For <context>, we <decision>, to <quality>, accepting <downside>.>" records a PADR in decisions/.
- Research: collect benchmarks and references in materials/ (created with its first file).
- On acceptance (plan-accept): devkit spec proposal accept-plan dispatch-package --by user --mode accept_only, run from the base
  checkout, records gate:plan-accept and status: accepted and merges the Planning branch; an eligible draft may
  instead be accepted with devkit spec proposal accept dispatch-package --by user --direct --note on the base, without Planning.
  Development starts with devkit spec proposal handoff dispatch-package.
- On rejection: no worker runs and status: rejected is never written on the base. One base commit deletes this
  proposal and keeps what is still useful (the rejection ADR when the rejection is lasting, research, open feedback,
  the prerequisite disposition), with the user's decision and reason as a decision sentence in its message (no quote);
  then devkit worktree finish plan-dispatch-package --discard deletes the Planning branch unmerged.
-->
