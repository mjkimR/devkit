---
id: PROP-dispatch-package
title: Cross-Agent Codex Dispatch Package and Global Tool Cutover Readiness
summary: "Add devkit-dispatch with the devkit codex streaming CLI plugin, an orchestrate-codex bundle that runs from the global devkit tool, and the extended global uv tool release closure enabling ../setup-scripts agentkit retirement."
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
      `codex sandbox` probe was denied in turn 1, and by the user's decision (answer-01 q2) the premise stays
      source-derived and unverified, with no probe: a failure found in use is fixed later.
   4. **Duplicate review**: the lead brief demands its own independent technical reviewer (`SKILL.md:75-79`) and Neon
      runs a read-only `luna` probe (`references/acceptance.md:38-64`) on top of SDD `code-reviewer` and
      `reconcile-reviewer` envelopes (`CAP-DLV-delivery-workflows`).
3. **No global closure exists**: the only release variant that installs a `uv tool` is `tool` (`devkit-dist` with
   `devkit-agt`, `scripts/releases/install.py:19`); `devkit-essential` and `devkit-dispatch` exist only in proposals
   and `MS-agent-asset-consolidation`.

**Hypothesis**: A `packages/devkit-dispatch` plugin carrying the Codex runner as `devkit codex`, an `orchestrate-codex`
bundle that calls it through the user's global devkit tool, and the existing `tool` release closure extended with it
let `../setup-scripts` and `../../config/cli-tools.yaml` retire `agentkit` in a post-landing external cutover, while
the skill covers one scenario (answer-01 q1): an Antigravity lead (Neon) that only relays between the user and a
Codex run doing all the work, and performs after acceptance what the Codex sandbox structurally cannot, its commits
(section 3.3).

## 2. Technical Spike Questions (answered by Planning turn 1)

- **Q1 (shadowing of `devkit codex`)**: settled by D6 and `PADR-global-tool-dispatch-invocation`: the skill resolves
  the global tool executable once per run; devkit-dist is unchanged.
- **Q2 (`.devkit/` workspace rules)**: settled by D10 and section 3.3; deeper SDD write dispatch is q4 of turn 2.
  `plan-intent` is no longer a gate (`ADR-remove-plan-intent-gate`).
- **Q3 (worktree `--cd` alignment)**: no task worktree is used: the Codex run works in `--cd` and never commits, and
  session depth needs no worktree (item 2.3; unprobed by answer-01 q2).
- **Q4 (closure and cutover)**: settled by D8 (the existing `tool` variant) and section 3.5 (checklist).

## 3. Proposed Design & Impact

Dependencies by deliverable: D1 to D7 and D9 to D11 need neither prerequisite; the `tool` closure member
`devkit-essential` (D8) needs `PROP-essential-package`; cutover step 3 needs the global scope of
`PROP-dist-global-scope`. `depends_on` keeps both because the proposal lands as one unit.

### 3.1 Package `packages/devkit-dispatch` (`devkit_dispatch`)

- **D1 Package shape** (new path `packages/devkit-dispatch/` under the owned `packages/`): runtime dependencies
  `click`, `devkit-core`, `devkit-cli`, `devkit-advisory` and `devkit-dist` at exact release pins
  (`ARCH-07-deployment`), as `devkit-viewer` does; no `devkit-agt` and no `devkit_agt` import (its own read-only Git
  helpers replace `gitutil.head_sha`). One feature `codex` with the layers it needs (`cli`, `usecases`, `services`,
  `models`; `ARCH-05-2-components`), declared in `.devkit/architecture.toml`. Entry points: `devkit.commands` `codex`
  and `devkit.bundles` `orchestrate-codex`.
- **D2 Command surface**: `devkit codex run`, `resume <session-id>`, `status`, `fingerprint`, with the retired
  runner's options (`--cd`, `--sandbox workspace-write|read-only`, `--model <alias|slug>`, `--effort`, `--worktree`,
  `--timeout`, `--save-log`, `--prompt` or stdin) plus `--format text|json` (`CAP-CLI-agent-cli-toolkit`). Overrides
  move to `DEVKIT_CODEX_MODELS_CACHE`, `DEVKIT_CODEX_BIN` and `DEVKIT_CODEX_STATE_DIR`; the `AGENTKIT_*` names are not
  read. No sandbox bypass is accepted. `--worktree` keeps forwarding Codex's own managed worktree for concurrent
  standalone runs.
- **D3 Errors**: `AdvisoryError` subclasses with `CODEX_` codes (`ARCH-05-3-command-plugins` §3): not installed,
  writer active, timeout, quota, run failed, invalid models cache or model, and a failed Git read; an effort outside
  the grammar `[a-z]+`, or outside the cache's levels when it lists them, is `ARGUMENT_INVALID` before any `-c` value
  is built. An unknown JSONL or cache shape is a coded error, never a traceback.
- **D4 Staging-independent fingerprint**: the digest covers HEAD and a sorted list of (path, mode, content hash or
  deletion marker) for every path whose working-tree state differs from HEAD, untracked non-ignored paths included,
  so `git add`, `git add -N` and unstaging never change it; Git reads are read-only (no object writes,
  `--no-optional-locks`), a failed Git read is a coded error and never a digest, and `not-git` stays the value
  outside Git. Chosen over a port as-is because acceptance compares digests before and after a run, and index-only
  changes are today's documented false mismatch (`acceptance.md:70-71`); moonshot idea 2. Tests cover
  untracked, staged and unstaged states of one change giving one digest.
- **D5 State and logs**: run status lives under a per-user directory in the temporary directory; status holds
  counts, item types and short outcome summaries, never prompt, command, path inside the workspace or output text.
  `--save-log` stays opt-in, writes the raw event stream owner-only and is documented as unredacted.
- **D6 Invocation (Q1)**: `PADR-global-tool-dispatch-invocation`. Outputs of `devkit codex` suggest no devkit
  invocation in `fix` fields, so `CAP-DIST-context-and-playbooks` stays true without a project.
- **D9 Writer lock**: the live-writer lock is an advisory file lock (`fcntl.flock`) held for the whole run, released
  by the kernel when the process ends; the recorded process ID is holder information only. This replaces the
  retired runner's create-then-write PID file, under which a concurrent reader could clear a fresh lock and two
  writers could start (`exec_stream.py:335-365`). Tests cover two concurrent acquisitions.

### 3.2 Bundle `orchestrate-codex`

- **D7 Skill shape (answer-01 q3: Antigravity only)**: absorbs `SKILL.md` and
  `references/{acceptance,continue,moonshot}.md` as a skill asset with only `variants.antigravity` and no `source`
  (`CAP-DIST-manifest-spec`), so no other agent gets a projection; `devkit sync` reports `ASSET_UNPROJECTED` for the
  other selected agents, accepted. `invocation = "user"`, `context_prerequisite = false`, no `auto_select`, invocation
  policy only in `bundle.toml`; shipped text cites no document ID of this repository (`CAP-DIST-content-packages`).
  Codex reads the shared `.agents/skills/` (`CAP-DIST-agent-projections`), so the body opens with its host guard: it
  is for the Antigravity lead only, runs only on the user's explicit request, and stops with a host-mismatch report
  when its Antigravity tools (`run_command`, `invoke_subagent`) are unavailable. It installs in a project
  (`devkit add orchestrate-codex`) or at user-global scope, following the global-scope direction of
  `PROP-dist-global-scope`, whose projection of a variant-only skill is a premise of cutover step 3 (scout-06).
- **Preflight**: the skill resolves `"$(uv tool dir --bin)/devkit"` once, checks that it serves `codex`, and uses
  that literal absolute path in every later command and in the acceptance reviewer's handoff (stable command
  allowlisting); without it, the skill stops with the install instruction.
- **D10 Roles and mode detection**: one scenario in every repository: the Codex run does all the work, Neon briefs,
  relays questions and results, accepts with the fingerprint and a read-only `luna` probe, and performs after
  acceptance only what the Codex sandbox cannot, the commits the user authorizes. The brief's Git boundary is always
  "Do not commit, push, or publish", so the Codex run never attempts a commit (no refused operation is rerouted). The
  skill looks for `.devkit/config.toml` only at the Git top level of `--cd` (or `--cd` itself outside Git), never in
  parent directories (a user-global devkit root must never match), reads the development approach through the global
  tool's `devkit config show`, and states the mode before dispatch (moonshot idea 4):
  - **Standalone** (no `.devkit/`) and **adaptive-dev**: today's flow; under adaptive-dev, Neon acts as the adaptive
    Host and the brief states that commit authority is not granted (`adaptive-dev` delegation reference).
  - **SDD, read-only**: `--sandbox read-only` investigation, review and design dispatch; writes and records nothing.
  - **SDD, write**: section 3.3.
- **Lead brief**: starts with `$orchestrate` when available (the unified orchestration skill of
  `PROP-essential-package`) and always keeps one sentence asking for an independent read-only review, since Neon
  cannot see whether Codex resolves `$orchestrate`; the brief drops the retired skill's longer technical-review list.

### 3.3 Write dispatch in an `sdd` workspace (D11; deeper depths: q4)

The user's direction (answer-01 q1) has Codex do all the work and Neon make the commits the SDD lifecycle needs.
Within this proposal's boundaries that holds only where SDD keeps no records (scout-05):

- **D11 Session depth only**: in an `sdd` workspace the brief tells the Codex run to classify the task by the
  repository's spec guidance before changing anything. A `session` task writes no Unit, records or worktree
  (`CAP-DLV-project-policy`), so the run changes files without committing, Neon accepts as in every mode and commits
  when the user authorizes, as a session task's commit is a separate event. A `spec` or `proposal` task makes the run
  stop before its first change and report the classification; Neon presents it and dispatches nothing more for that
  task, and the user runs it in an SDD Host session.
- **Why not deeper**: a `spec` or `proposal` activity has one orchestrator that commits its own records at fixed
  points, and handoff, acceptance and worktree steps write Git (`CAP-DLV-delivery-roles` rule 3,
  `CAP-DLV-delivery-workflows` rule 18). A sandboxed Codex run cannot make those commits, and Neon making them on its
  behalf is a split Host and, read literally, the route switch the spec bundle's completion reference forbids
  ("Never switch execution routes to evade a host refusal"). The smallest contract change that would admit it is one
  ADR clause letting a sandboxed Host session hand an already-authorized refused Git step to the user-facing session,
  which performs it and resumes the run from committed records, overriding those three clauses; it lies in
  `docs/decisions/` and `packages/devkit-spec/`, both excluded here. Whether to take it, now or as a follow-up, is q4.
- Excluded by the user: the Codex run as SDD Host with a widened writable root (turn 1 option b) and any
  spec-delegate or separate-process worker change (turn 1 option c).

### 3.4 Release closure, smoke tests and documentation

- **D8 Extend the existing `tool` variant**: `scripts/releases/install.py` `tool` installs one `uv tool` from
  `devkit-dist` with `devkit-agt`, `devkit-essential` and `devkit-dispatch`. Release notes are generated per tag, so
  earlier published lines keep working and the new line installs a superset; one variant keeps one smoke path and
  one documented tool form. `devkit-catalog` is not added: no requirement of this proposal needs it in the tool
  closure. `ARCH-07-deployment` and `ARCH-05-3-command-plugins` §2 state the closure.
- Wiring: root `pyproject.toml` (`[tool.uv.sources]`, pyright paths), `uv.lock`, `scripts/_lib.sh`
  (`module_short_names`: `dispatch`), `tests/e2e/smoke.sh` (wheel build, `tool` install with the new members,
  `devkit codex --help` from a non-devkit directory, `orchestrate-codex` bundle listing), `ARCH-05-1-containers`,
  `docs/development/reference/` (new dispatch page and index row), `README.md` and
  `guides/install/bundle-recommendations.md`.
- Tests port the 30 agentkit codex tests' behaviors to `packages/devkit-dispatch/tests/{unit,integration}` with a stub
  `codex` executable; no test calls the real Codex service.

### 3.5 Post-landing external cutover (outside devkit workers)

Run by the user after this proposal and both dependencies land on `main`:

1. Install the global tool from the `tool` closure (workbench `config/cli-tools.yaml`: replace
   `setup-scripts/tools/agentkit` with `devkit/packages/devkit-dist` and `with_editable` entries for `devkit-core`,
   `devkit-cli`, `devkit-advisory`, `devkit-agt`, `devkit-essential` and `devkit-dispatch`; `scripts/init.py` installs
   it).
2. Check `"$(uv tool dir --bin)/devkit" codex --help` and one `devkit codex run --sandbox read-only` smoke in a scratch
   repository.
3. Sync `orchestrate-codex` to the user-global scope (`PROP-dist-global-scope`) and remove the old
   `../setup-scripts/modules/agents/skills/orchestrate-codex` link; until the global scope projects the Antigravity
   variant, install it per project with `devkit add orchestrate-codex`.
4. In `../setup-scripts`: retire `tools/agentkit` except the clipboard utilities (`copy-diff`, `prompt`, kept as an
   independent non-agent tool), retire `polish-doc`, headless `agy` and `modules/agents/skills/*/`, and turn
   `modules/agents/skills/install.sh` into a wrapper that installs the global devkit tool and runs the global sync.
5. Remove `AGENTKIT_CODEX_*` overrides from shell profiles if any.

### Success outcomes

- `devkit codex run|resume|status|fingerprint` behave as the retired runner's commands do, with coded advisories,
  `--format json`, one writer per workspace under concurrent starts, and a fingerprint that staging alone never
  changes.
- `orchestrate-codex` deploys through `devkit add` or the global sync and runs the standalone flow through the global
  tool in a repository without devkit, in an adaptive-dev repository, and for read-only dispatch in an `sdd`
  repository.
- In an `sdd` repository a write dispatch runs for a `session` task and stops after classification for a `spec` or
  `proposal` task (D11, unless q4 widens it); the Codex run never commits, and Neon commits only after acceptance
  with the user's authorization.
- The `tool` closure installs in `tests/e2e/smoke.sh` and serves `devkit codex --help` outside any project;
  `just test-dist` still runs without `devkit-agt`.

### Non-Goals

- Extracting `devkit-essential` bundles (`PROP-essential-package`) or the user-global distribution scope
  (`PROP-dist-global-scope`).
- Changing devkit-dist command lookup, `HARNESS_COMMANDS` or the spec bundle's Host and worker contracts: the Codex
  run as SDD Host with a widened writable root, a separate-process SDD worker, and (pending q4) a handover of refused
  Git steps for `spec` or `proposal` work.
- Lead consoles other than Antigravity (Claude Code, Codex) and broader routing between agents: deferred by the user,
  who may extend this later or evaluate an external router instead.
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
| D4 | Path-level, staging-independent fingerprint | Acceptance compares digests; documented false mismatch (challenger-01 #8) |
| D5 | Status without text; raw log opt-in and owner-only | Hard invariant: no secrets in logs or status |
| D6 | Global tool invocation, resolved once per run | `PADR-global-tool-dispatch-invocation`; challenger-01 #14 |
| D7 | Antigravity-only variant with a host guard in its text; user-invoked, no context prerequisite, no repository document IDs | answer-01 q3; no per-host asset filter exists (scout-06); `CAP-DIST-manifest-spec`, `CAP-DIST-content-packages` |
| D8 | Extend the existing `tool` variant; no catalog | One smoke path and form; per-tag notes (challenger-01 #10) |
| D9 | Kernel file lock for the writer | Two-writer race in the retired lock (challenger-01 #9) |
| D10 | One scenario: Codex does the work and never commits, Neon relays, accepts and commits after acceptance; mode by Git top level and approach | answer-01 q1; adaptive-dev has no SDD records (`CAP-DLV-project-policy`); challenger-01 #1, #6 |
| D11 | SDD write dispatch for `session` tasks; `spec` and `proposal` tasks stop after classification | answer-01 q1 within the boundaries; one orchestrator and executor-committed records (scout-05); deeper is q4 |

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
