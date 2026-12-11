---
id: PROP-dispatch-package
title: Cross-Agent Codex Dispatch Package and Global Tool Cutover Readiness
summary: "Add devkit-dispatch with the devkit codex streaming CLI plugin, an orchestrate-codex bundle that runs from the global devkit tool, and a full global uv tool release closure enabling ../setup-scripts agentkit retirement."
status: reviewing                     # draft | reviewing | accepted
created_at: 2026-12-11
target_area: capabilities/delivery/
priority: high                        # critical | high | medium | low
size: M                               # advisory estimate, gates nothing: S | M | L | XL (dependent waves)
planning_effort: high                 # low | medium | high (hint for Planning)
dev_effort: high                      # low | medium | high (hint for Development)
milestone: MS-agent-asset-consolidation
depends_on: [PROP-essential-package, PROP-dist-global-scope]
boundaries:
  owns:
    - docs/architecture/
    - docs/capabilities/delivery/
    - docs/development/reference/
    - guides/
    - packages/
    - scripts/
    - tests/e2e/
    - .devkit/architecture.toml
    - pyproject.toml
    - uv.lock
    - README.md
  excludes:
    - packages/devkit/
    - packages/devkit-dist/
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

Cross-agent orchestration between Antigravity (Gemini, the lead console "Neon") and Codex CLI lives in
`../setup-scripts` (`tools/agentkit` and `modules/agents/skills/orchestrate-codex`), outside devkit governance, tests
and distribution. Evidence below is rechecked at worktree HEAD `535ebecf8` and in the external checkouts on 2026-12-11
(`envelopes/scout-01.yaml` to `scout-04.yaml`, `materials/20261211-dispatch-package-moonshot.md`).

1. **`../setup-scripts/tools/agentkit/src/agentkit/` inventory (5,931 lines in 32 Python files, `wc -l`)**:
   - **1,155 lines** are the Codex headless runner (`codex/exec_stream.py` 890, `codex/client.py` 73,
     `commands/codexcmd.py` 189, `codex/__init__.py` 3): `agentkit codex run|resume|status|fingerprint`, family alias
     resolution (`astra`, `luna`, `terra`, `sol`) from `~/.codex/models_cache.json`, effort validation, JSONL stream
     filtering, live-writer locks and run status snapshots under the temporary directory, and a workspace fingerprint.
     It imports only `errors.py` (its `CODEX_*` codes) and `gitutil.head_sha` from the rest of agentkit
     (`exec_stream.py:30-40`). Its fingerprint hashes the index and the worktree separately, so `git add` alone changes
     it (`exec_stream.py:229-293`); the skill already treats such index-only changes as a manual mismatch case
     (`orchestrate-codex/references/acceptance.md:70-71`).
   - **4,396 lines** are superseded by devkit or slated for retirement (`repoconfig.py`, `commands/commitcmd.py`,
     `handoff/{work,runner,tasks,__init__}.py`, `errors.py`, `gitutil.py`, `commands/gitcmd.py`, `scratch.py`,
     `commands/scratch.py`; `polish-doc` and headless `agy`: `handoff/{polish,style}.py`, `commands/{handoff,agy}.py`,
     `agy/*`), and **380 lines** are human clipboard utilities (`devkit/*`, 236) and CLI glue (144).
2. **`orchestrate-codex` is unaware of `.devkit/`** (`../setup-scripts/modules/agents/skills/orchestrate-codex/`):
   1. **Host ownership**: the skill makes Neon align requirements and delegate editing, deep exploration, test-fix
      loops and worker management to a Codex lead (`SKILL.md:15-19`), while `/spec-orchestrate` makes the session agent
      the SDD Host that spawns `git-operator` and workers
      (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-orchestrate/SKILL.md:24-25`); on
      Antigravity `development-worker` is `unverified` and has no subagent tool
      (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/development-worker.md:19-22`).
   2. **Commit policy**: the skill's brief defaults to "Do not commit, push, or publish" (`SKILL.md:66-68`), while SDD
      commits records and code on activity branches (`development-worker.md:49`,
      `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/SKILL.md.jinja:58`).
   3. **Headless Codex cannot write Git metadata**: under `--sandbox workspace-write`, `<writable root>/.git` and a
      linked worktree's resolved gitdir are read-only, and `codex exec` rejects approval requests instead of asking
      (Codex `rust-v0.172.0`: `codex-rs/protocol/src/permissions.rs` `default_read_only_subpaths_for_writable_root`,
      `codex-rs/exec/src/lib.rs:2412`). A headless Codex run therefore cannot commit, in place or in a sibling task
      worktree (`CAP-WT-task-worktrees`), without a widened writable root or automatic approval review. A local
      `codex sandbox` probe of this was denied in this turn; the finding is source-derived.
   4. **Duplicate review**: the lead brief demands its own independent technical reviewer (`SKILL.md:75-79`) and Neon
      runs a read-only `luna` probe (`references/acceptance.md:38-64`) on top of SDD `code-reviewer` and
      `reconcile-reviewer` envelopes (`CAP-DLV-delivery-workflows`).
3. **No global closure exists**: the only release variant that installs a `uv tool` is `tool` (`devkit-dist` with
   `devkit-agt`, `scripts/releases/install.py:19`); `devkit-essential` and `devkit-dispatch` exist only in proposals
   and `MS-agent-asset-consolidation`.

**Hypothesis**: A `packages/devkit-dispatch` plugin carrying the Codex runner as `devkit codex`, an `orchestrate-codex`
bundle that calls it through the user's global devkit tool, and an additive full global `uv tool` release variant let
`../setup-scripts` and `../../config/cli-tools.yaml` retire `agentkit` in a post-landing external cutover, while the
skill never collides with SDD in `.devkit/` workspaces (section 3.3, q1).

## 2. Technical Spike Questions (answered by Planning turn 1)

- **Q1 (shadowing of `devkit codex`)**: settled by D6 and `PADR-global-tool-dispatch-invocation`: the skill resolves
  the global tool executable at run time; devkit-dist is unchanged.
- **Q2 (`.devkit/` workspace rules)**: open as q1 of this turn's `worker` envelope. A headless Codex SDD Host cannot
  commit under the default sandbox (item 2.3), and `plan-intent` is no longer a gate (`ADR-remove-plan-intent-gate`).
- **Q3 (worktree `--cd` alignment)**: folded into q1; neither in-place nor sibling worktrees let a headless Codex run
  commit without widening the sandbox.
- **Q4 (closure and cutover)**: settled by D8 (additive variant) and section 3.5 (checklist).

## 3. Proposed Design & Impact

### 3.1 Package `packages/devkit-dispatch` (`devkit_dispatch`)

- **D1 Package shape** (new path `packages/devkit-dispatch/` under the owned `packages/`): runtime dependencies `click`, `devkit-core`, `devkit-cli`, `devkit-advisory` and `devkit-dist`
  at exact release pins (`ARCH-07-deployment`), as `devkit-viewer` does; no `devkit-agt` and no `devkit_agt` import
  (its own Git HEAD helper replaces `gitutil.head_sha`). One feature `codex` with the layers it needs (`cli`,
  `usecases`, `services`, `models`; `ARCH-05-2-components`), declared in `.devkit/architecture.toml`. Entry points:
  `devkit.commands` `codex` and `devkit.bundles` `orchestrate-codex`.
- **D2 Command surface**: `devkit codex run`, `resume <session-id>`, `status`, `fingerprint`, with the retired
  runner's options (`--cd`, `--sandbox workspace-write|read-only`, `--model <alias|slug>`, `--effort`, `--worktree`,
  `--timeout`, `--save-log`, `--prompt` or stdin) plus `--format text|json` (`CAP-CLI-agent-cli-toolkit`). Overrides
  move to `DEVKIT_CODEX_MODELS_CACHE`, `DEVKIT_CODEX_BIN` and `DEVKIT_CODEX_STATE_DIR`; the `AGENTKIT_*` names are not
  read. No sandbox bypass is accepted. `--worktree` keeps forwarding Codex's own managed worktree for concurrent
  standalone runs.
- **D3 Errors**: `AdvisoryError` subclasses with `CODEX_` codes (`ARCH-05-3-command-plugins` §3): not installed,
  writer active, timeout, quota, run failed, and invalid models cache or model; an effort outside the grammar
  `[a-z]+`, or outside the cache's levels when it lists them, is `ARGUMENT_INVALID` before any `-c` value is built.
  An unknown JSONL or cache shape is a coded error, never a traceback.
- **D4 Staging-independent fingerprint**: the digest covers HEAD, the net diff of the working tree against HEAD and
  the contents of untracked, non-ignored files, so staging alone never changes it; `not-git` stays the value outside
  Git. Chosen over a port as-is because acceptance compares digests before and after a run, and index-only changes
  are today's documented false mismatch (`acceptance.md:70-71`); moonshot idea 2.
- **D5 State and logs**: locks and run status live under a per-user directory in the temporary directory; status
  holds counts, item types and short outcome summaries, never prompt, command, path inside the workspace or output
  text. `--save-log` stays opt-in, writes the raw event stream owner-only and is documented as unredacted.
- **D6 Invocation (Q1)**: `PADR-global-tool-dispatch-invocation`. Outputs of `devkit codex` suggest no devkit
  invocation in `fix` fields, so `CAP-DIST-context-and-playbooks` stays true without a project.

### 3.2 Bundle `orchestrate-codex`

- **D7 Skill shape**: absorbs `SKILL.md` and `references/{acceptance,continue,moonshot}.md`; `invocation = "user"`,
  `context_prerequisite = false`, no `auto_select`, invocation policy only in `bundle.toml`
  (`CAP-DIST-manifest-spec`); shipped text cites no document ID of this repository (`CAP-DIST-content-packages`).
  It is eligible for project and user-global installation; global installation follows the direction of
  `PROP-dist-global-scope` (standalone skills may be synced to `$HOME`).
- **Standalone mode** (no `.devkit/config.toml` up from `--cd`): keeps today's flow: Neon aligns and briefs, the
  Codex lead runs through `devkit codex run`, the brief's Git boundary defaults to "Do not commit, push, or publish",
  and Neon accepts with the fingerprint and a read-only `luna` probe. The lead brief starts with `$orchestrate` when
  that skill is installed (the unified orchestration skill of `PROP-essential-package`) and drops its own
  technical-review instructions; without it, the brief keeps one sentence asking for an independent read-only review.
- **Mode statement**: the skill states the mode it detected before dispatch (moonshot idea 4). The `.devkit/`
  behavior is q1.

### 3.3 `.devkit/` workspace behavior (open: q1)

A headless Codex run cannot commit under `workspace-write` (item 2.3), so the original "Codex lead as SDD Host" mode
needs either a widened sandbox or another actor model. The options and the recommendation are q1 of this turn's
`worker` envelope; until it is answered, the planned behavior is option (a): in a `.devkit/` workspace the skill stops
before dispatch with the reason, and a follow-up draft proposal owns a workspace mode.

### 3.4 Release closure, smoke tests and documentation

- **D8 Additive variant**: a new `scripts/releases/install.py` variant `tool-full` installs one `uv tool` from
  `devkit-dist` with `devkit-agt`, `devkit-essential`, `devkit-catalog` and `devkit-dispatch`; the existing `tool`
  variant and its URL set stay unchanged, so published install lines keep working. `ARCH-07-deployment` lists the
  variant; `ARCH-05-3-command-plugins` §2 states that a project-independent plugin ships in that closure (PADR).
- Wiring: root `pyproject.toml` (`[tool.uv.sources]`, pyright paths), `uv.lock`, `scripts/_lib.sh`
  (`module_short_names`: `dispatch`), `tests/e2e/smoke.sh` (wheel build, `tool-full` install, `devkit codex --help`
  from a non-devkit directory, `orchestrate-codex` bundle listing), `ARCH-05-1-containers`,
  `docs/development/reference/` (new dispatch page and index row), `README.md` and
  `guides/install/bundle-recommendations.md`.
- Tests port the 30 agentkit codex tests' behaviors to `packages/devkit-dispatch/tests/{unit,integration}` with a stub
  `codex` executable; no test calls the real Codex service.

### 3.5 Post-landing external cutover (outside devkit workers)

Run by the user after this proposal and both dependencies land on `main`:

1. Install the global tool from the `tool-full` closure (workbench `config/cli-tools.yaml`: replace
   `setup-scripts/tools/agentkit` with `devkit/packages/devkit-dist` and `with_editable` entries for `devkit-agt`,
   `devkit-essential`, `devkit-catalog` and `devkit-dispatch`; `scripts/init.py` installs it).
2. Check `"$(uv tool dir --bin)/devkit" codex --help` and one `devkit codex run --sandbox read-only` smoke in a scratch
   repository.
3. Sync `orchestrate-codex` to the user-global scope (`PROP-dist-global-scope`) and remove the old
   `../setup-scripts/modules/agents/skills/orchestrate-codex` link.
4. In `../setup-scripts`: retire `tools/agentkit` except the clipboard utilities (`copy-diff`, `prompt`, kept as an
   independent non-agent tool), retire `polish-doc`, headless `agy` and `modules/agents/skills/*/`, and turn
   `modules/agents/skills/install.sh` into a wrapper that installs the global devkit tool and runs the global sync.
5. Remove `AGENTKIT_CODEX_*` overrides from shell profiles if any.

### Success outcomes

- `devkit codex run|resume|status|fingerprint` behave as the retired runner's commands do, with coded advisories,
  `--format json`, and a fingerprint that staging alone never changes.
- `orchestrate-codex` deploys through `devkit add` or the global sync and runs the standalone flow in a repository
  without devkit through the global tool.
- In a `.devkit/` workspace the skill behaves as q1 settles, and never commits, pushes or merges by its own default.
- `tool-full` installs in `tests/e2e/smoke.sh` and serves `devkit codex --help` outside any project; `just test-dist`
  still runs without `devkit-agt`.

### Non-Goals

- Extracting `devkit-essential` bundles (`PROP-essential-package`) or the user-global distribution scope
  (`PROP-dist-global-scope`).
- Changing devkit-dist command lookup, `HARNESS_COMMANDS` or the spec bundle's Host and worker contracts.
- Modifying `../setup-scripts` or `../../config/cli-tools.yaml` inside a devkit Development turn.
- Porting `polish-doc`, headless `agy`, the agentkit commit, handoff and scratch subsystems, `CodexClient` used by
  `agentkit handoff work`, or the clipboard helpers.
- A dispatch ticket, event ledger or compatibility shim for `agentkit` flags (moonshot material).

### Planning decisions

| ID | Decision | Deciding driver |
| --- | --- | --- |
| D1 | Plugin package without `devkit-agt`, one `codex` feature | `ARCH-05-1-containers` dependency direction; viewer precedent |
| D2 | Carry the four commands and options; `DEVKIT_CODEX_*` overrides | Success outcome 1; agentkit retires, so no alias |
| D3 | `CODEX_` advisory codes; effort grammar checked before `-c` | `ARCH-05-3-command-plugins` §3; unescaped TOML value (`exec_stream.py:768-769`) |
| D4 | Staging-independent fingerprint | Acceptance compares digests; documented false mismatch |
| D5 | Status without text; raw log opt-in and owner-only | Hard invariant: no secrets in logs or status |
| D6 | Global tool invocation from the skill | `PADR-global-tool-dispatch-invocation` |
| D7 | User-invoked skill, no context prerequisite, no repository document IDs | `CAP-DIST-manifest-spec`, `CAP-DIST-content-packages` |
| D8 | Additive `tool-full` variant | Published install lines are an external contract (direction axis 2) |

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
