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
depends_on: [SPEC-essential-package, SPEC-dist-global-scope]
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
      worktree (`CAP-WT-task-worktrees`), without a widened writable root or automatic approval review. The user's
      own Codex setup already grants `.git` and the uv cache through a permission profile
      (`../setup-scripts/modules/agents/permissions/README.md`), but a command-line `--sandbox` flag, which
      `devkit codex run` always passes, takes precedence over that profile (same README). By the user's decision
      (answer-01 q2) these premises stay source-derived and unverified, with no probe, as do the ones
      D10 adds: a writable root on the Git common directory lifts the protected `.git` subpath, `codex exec resume`
      accepts `--sandbox` and `--add-dir`, and Codex subagents spawn under `codex exec` with the inherited sandbox. A
      failure found in use is fixed later.
   4. **Duplicate review**: the lead brief demands its own independent technical reviewer (`SKILL.md:75-79`) and Neon
      runs a read-only `luna` probe (`references/acceptance.md:38-64`) on top of SDD `code-reviewer` and
      `reconcile-reviewer` envelopes (`CAP-DLV-delivery-workflows`).
3. **No global closure exists**: the only release variant that installs a `uv tool` is `tool` (`devkit-dist` with
   `devkit-agt`, `scripts/releases/install.py:19`); `devkit-essential` and `devkit-dispatch` exist only in proposals
   and `MS-agent-asset-consolidation`.

**Hypothesis**: A `packages/devkit-dispatch` plugin carrying the Codex runner as `devkit codex`, an `orchestrate-codex`
bundle that calls it through the user's global devkit tool, and the existing `tool` release closure extended with it
let `../setup-scripts` and `../../config/cli-tools.yaml` retire `agentkit` in a post-landing external cutover. The
skill covers one scenario (answer-02, correcting answer-01 q1): an Antigravity lead (Neon) is only the user's
interface, and a Codex run launched with the Git common directory as a writable root does all the work, its commits
included, under the repository's own agent instructions (section 3.3).

## 2. Technical Spike Questions (answered by Planning turn 1)

- **Q1 (shadowing of `devkit codex`)**: settled by D6 and `PADR-global-tool-dispatch-invocation`: the skill resolves
  the global tool executable once per run; devkit-dist is unchanged.
- **Q2 (`.devkit/` workspace rules)**: settled by D10 and section 3.3: the skill reads no `.devkit/`; the Codex run
  follows the repository's own agent instructions, so an SDD repository runs its lifecycle with the Codex run as the
  `direct`-mode Host. `plan-intent` is no longer a gate (`ADR-remove-plan-intent-gate`).
- **Q3 (worktree `--cd` alignment)**: `--cd` is the user's checkout; a sibling task worktree the repository's Git
  policy creates is reached by a writable root the user grants when the run names it (D10; unprobed by answer-01 q2).
- **Q4 (closure and cutover)**: settled by D8 (the existing `tool` variant) and section 3.5 (checklist).

## 3. Proposed Design & Impact

Dependencies by deliverable: D1 to D7, D9 and D10 need neither prerequisite; the `tool` closure member
`devkit-essential` (D8) needs `SPEC-essential-package`; D11 and cutover step 3 need both, for the
`global_eligible` key and the explicit `--global` installation of `SPEC-dist-global-scope`. `depends_on` keeps both because the proposal lands as one unit.

### 3.1 Package `packages/devkit-dispatch` (`devkit_dispatch`)

- **D1 Package shape** (new path `packages/devkit-dispatch/` under the owned `packages/`): runtime dependencies
  `click`, `devkit-core`, `devkit-cli`, `devkit-advisory` and `devkit-dist` at exact release pins
  (`ARCH-07-deployment`), as `devkit-viewer` does; no `devkit-agt` and no `devkit_agt` import (its own read-only Git
  helpers replace `gitutil.head_sha`). One feature `codex` with the layers it needs (`cli`, `usecases`, `services`,
  `models`; `ARCH-05-2-components`), declared in `.devkit/architecture.toml`. Entry points: `devkit.commands` `codex`
  and `devkit.bundles` `orchestrate-codex`.
- **D2 Command surface**: `devkit codex run`, `resume <session-id>`, `status`, `fingerprint`, with the retired
  runner's options (`--cd`, `--sandbox workspace-write|read-only`, `--model <alias|slug>`, `--effort`, `--worktree`,
  `--timeout`, `--save-log`, `--prompt` or stdin) plus a repeatable `--add-dir <dir>`, forwarded to Codex as an
  extra writable root of a `workspace-write` run and refused with `read-only`, and `--format text|json` (`CAP-CLI-agent-cli-toolkit`). Overrides
  move to `DEVKIT_CODEX_MODELS_CACHE`, `DEVKIT_CODEX_BIN` and `DEVKIT_CODEX_STATE_DIR`; the `AGENTKIT_*` names are not
  read. No sandbox bypass is accepted. `--worktree` keeps forwarding Codex's own managed worktree for concurrent
  standalone runs; the `orchestrate-codex` skill never passes it, so `--cd` is always the workspace it fingerprints.
- **D3 Errors**: `AdvisoryError` subclasses with `CODEX_` codes (`ARCH-05-3-command-plugins` §3): not installed,
  writer active, timeout, quota, run failed, invalid models cache or model, and a failed Git read; an effort outside
  the grammar `[a-z]+`, or outside the cache's levels when it lists them, is `ARGUMENT_INVALID` before any `-c` value
  is built. An unknown JSONL or cache shape is a coded error, never a traceback.
- **D4 Fingerprint ported as-is**: the retired digest of HEAD, the index and the working tree, `not-git` outside Git,
  with read-only Git reads (`--no-optional-locks`, no object writes) and a failed Git read as a coded error, never a
  digest; an unborn HEAD is an empty HEAD input, not a failed read. The skill no longer consumes it (D10 has no
  acceptance or currency check), so it stays for command parity, and the staging-independent redesign of turn 1 is
  dropped with the acceptance probe it served (challenger-03 #6, challenger-04 #1).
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
  `references/continue.md`, rewritten to D10; `references/acceptance.md` (the removed probe flow) and
  `references/moonshot.md` (a second, `--worktree` scenario the user deferred) are not carried. It is a skill asset
  with only `variants.antigravity` and no `source` (`CAP-DIST-manifest-spec`), so no other agent gets a projection; `devkit sync` reports `ASSET_UNPROJECTED` for the
  other selected agents, accepted. `invocation = "user"`, `context_prerequisite = false`, `global_eligible = true`
  (D11), no `auto_select`, invocation policy only in `bundle.toml`; shipped text cites no document ID of this
  repository (`CAP-DIST-content-packages`). Codex reads the shared `.agents/skills/` (`CAP-DIST-agent-projections`),
  so the body opens with its host guard: it is for the Antigravity lead only, runs only on the user's explicit
  request, and stops with a host-mismatch report unless it can run a background command, wait for it and resume it;
  current Antigravity tool names appear only as examples, and the guard is checked by review (scout-06). It installs
  in a project (`devkit add orchestrate-codex`) or with `devkit add --global orchestrate-codex` (D11).
- **Preflight**: the skill resolves `"$(uv tool dir --bin)/devkit"` once, checks that it serves `codex`, and uses
  that literal absolute path in every later `devkit codex` command (stable command allowlisting); without it, the
  skill stops with the install instruction. The skill calls no other devkit command (`PADR-global-tool-dispatch-invocation`).
- **D10 One scenario, no modes (answer-02)**: the Codex run does all the work; Neon is the user's interface.
  - **Codex run**: works in `--cd` under the repository's own agent instructions (`AGENTS.md` and any guidance they
    load, read with the repository's own invocation forms), makes the commits those instructions or the user's
    request call for, and never pushes or publishes. It ends its turn, instead of deciding, at every question,
    approval request or gate decision that belongs to the user, and at every operation its sandbox refuses, naming
    the operation, target and reason. Where the repository's workflow offers execution modes, it runs in `direct`
    mode (section 3.3). Its final message names the worktree and head that hold its result. The skill picks no mode
    by reading `.devkit/`.
  - **Neon**: aligns the request with the user, briefs and launches the run, relays each question, gate request or
    refused operation to the user verbatim with its options, resumes the run (`devkit codex resume`) with the user's
    decision verbatim, and presents the result. A refused operation that no path grant resolves (network access, a
    push, a pull request) is a blocker: the user performs it outside the run, and Neon resumes with the user's report
    of the outcome, performed or declined. Neon edits no file and runs no Git write, and presents the result with the
    worktree and head the run named.
  - **Writable roots**: every `workspace-write` launch and resume passes `--add-dir` for the absolute Git common
    directory of `--cd` (when `--cd` is in Git) and for `uv cache dir`, the two grants the user's own Codex profile
    makes, because the command-line sandbox flag replaces that profile, plus every path the user granted earlier in
    the same dispatch. A further path the run names (a sibling task worktree, `CAP-WT-task-worktrees`) joins them
    only with the user's grant for that path. A `read-only` dispatch passes none.
  - **Review**: the brief keeps one sentence asking for an independent read-only review of the result by the Codex
    run (in a repository with its own review stages, those stages); Neon runs no separate `luna` probe (item 2.4).
- **Lead brief**: carries the D10 clauses of the Codex run, starts with `$orchestrate` when available (the unified orchestration skill of
  `SPEC-essential-package`) and always keeps the review sentence, since Neon cannot see whether Codex resolves
  `$orchestrate`; the brief drops the retired skill's longer technical-review list and its "Do not commit" default.

### 3.3 SDD repositories (D10 applied)

In a repository whose approach is `sdd`, the Codex run reads it from its own instructions and runs the lifecycle as
the session's Host in `direct` mode, like any session agent there; the brief asks for `direct` mode, since execution
mode is the Host's judgment (`ARCH-04-2-delivery-policy`) and under `codex exec` the Host lacks the approval
capability workers need, for which `CAP-DLV-delivery-roles` selects Host direct execution. Read-only reviewer roles still
spawn as the lifecycle requires (an unverified premise, item 2.3). The Codex run therefore owns every
stage, record and commit of its activity, a depth raise, a commit-gate refusal and integration included, as one
orchestrator (`CAP-DLV-delivery-roles` rule 3, `CAP-DLV-delivery-workflows` rule 18). Its user-owned decisions
(`ask` gates, `Direction tradeoff:` questions, depth confirmations) reach the user through Neon as the one user
channel, and its answers go back in the resume prompt; questions never assume the asker waits
(`ADR-retire-host-less-topology`). Paths outside its sandbox follow the existing rule that the user may grant the path
instead of a per-operation approval (`CAP-DLV-delivery-roles`, `CAP-WT-task-worktrees`); a push or pull request the
Git policy needs is an unavailable action the run reports as a blocker. No SDD contract changes, and Neon makes no
Git step, so nothing reroutes a refused operation. Excluded by the user: an SDD Host redesign beyond this, a
separate-process SDD worker and any spec-delegate change.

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
- **D11 Global eligibility**: global installation is always an explicit `--global` call and each globally installable
  skill or subagent declares `global_eligible = true` (the global-scope decisions of `SPEC-dist-global-scope`).
  Marking the shipped essential assets is owned by neither dependency: `SPEC-dist-global-scope` leaves it to
  `SPEC-essential-package`, which leaves the global default to `SPEC-dist-global-scope`; this proposal lands after
  both and its cutover needs it, so it takes it under the owned `packages/`. `orchestrate-codex` declares the key, as
  do the five skills of `essential:skills` and the five generic subagents of `essential:subagents`, which the
  brief's `$orchestrate` delegates to in repositories without devkit. Development checks that each marked body is
  standalone: it works without `.devkit/` or a project document, and a conditional mention ("where `.devkit/`
  exists") is allowed. Since global scope refuses a whole selection holding an ineligible asset, a body that fails is
  not silently left unmarked: Development raises it as a question, naming the remedy of `SPEC-dist-global-scope`, a
  global-only preset in `devkit-essential`. The unprojected orchestration document takes no key. The
  accepted wording of `SPEC-essential-package` that `essential:skills` installs at user-global scope by default yields
  to the explicit `--global` call.
- A bundle-content integration test pins in the shipped `SKILL.md` each clause of rule drafts 14-18: the
  `uv tool dir --bin` preflight, no other devkit command, `--add-dir` for the Git common directory and `uv cache dir`
  on launch and resume, the verbatim relay and resume, no Git write by the lead and no `--worktree`.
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
3. Install the global assets with explicit calls (`SPEC-dist-global-scope`, D11): `devkit add --global
   essential:skills`, `devkit add --global essential:subagents` and `devkit add --global orchestrate-codex`, all
   through the global tool's executable; then remove the old
   `../setup-scripts/modules/agents/skills/orchestrate-codex` link. Until the global scope projects the Antigravity
   variant, install `orchestrate-codex` per project with `devkit add orchestrate-codex`.
4. In `../setup-scripts`: retire `tools/agentkit` except the clipboard utilities (`copy-diff`, `prompt`, kept as an
   independent non-agent tool), retire `polish-doc`, headless `agy` and `modules/agents/skills/*/`, and turn
   `modules/agents/skills/install.sh` into a wrapper that installs the global devkit tool and runs the global sync.
5. Remove `AGENTKIT_CODEX_*` overrides from shell profiles if any.

### Success outcomes

- `devkit codex run|resume|status|fingerprint` behave as the retired runner's commands do, with coded advisories,
  `--format json`, one writer per workspace under concurrent starts, and a fingerprint that fails with a coded error
  instead of a digest when Git cannot be read.
- `orchestrate-codex` deploys through `devkit add` or `devkit add --global`, and its shipped text instructs one flow
  in every repository, pinned by a bundle-content test (rule drafts 14-18): the Codex run does the work and commits
  under the repository's own instructions with the Git common directory and the uv cache as writable roots on every
  launch and resume, never pushes, and runs in `direct` mode where modes exist; Neon relays every user decision,
  refused operation and blocker verbatim and runs no Git write.
- In an `sdd` repository the instructed flow carries a session, spec or proposal activity with the Codex run as its
  `direct`-mode Host, its records and commits included, up to any push or pull request the Git policy requires,
  which the user performs. Runtime behaviour under `codex exec` rests on the unverified premises of item 2.3.
- The `tool` closure installs in `tests/e2e/smoke.sh` and serves `devkit codex --help` outside any project;
  `just test-dist` still runs without `devkit-agt`.

### Non-Goals

- Extracting `devkit-essential` bundles (`SPEC-essential-package`) or the user-global distribution scope
  (`SPEC-dist-global-scope`).
- Changing devkit-dist command lookup, `HARNESS_COMMANDS` or the spec bundle's Host and worker contracts: no SDD Host
  redesign, separate-process SDD worker or orchestrated mode for the Codex run.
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
| D4 | Port the retired fingerprint with read-only Git reads and a coded Git error | Command parity; no skill consumer after the probe and currency check were dropped (challenger-03 #6, challenger-04 #1); a Git error yields no digest (challenger-01 #8) |
| D5 | Status without text; raw log opt-in and owner-only | Hard invariant: no secrets in logs or status |
| D6 | Global tool invocation, resolved once per run | `PADR-global-tool-dispatch-invocation`; challenger-01 #14 |
| D7 | Antigravity-only variant with a capability-based host guard in its text; user-invoked, no context prerequisite, globally eligible, no repository document IDs | answer-01 q3; no per-host asset filter exists (scout-06); `CAP-DIST-manifest-spec`, `CAP-DIST-content-packages`; challenger-02 #11 |
| D8 | Extend the existing `tool` variant; no catalog | One smoke path and form; per-tag notes (challenger-01 #10) |
| D9 | Kernel file lock for the writer | Two-writer race in the retired lock (challenger-01 #9) |
| D10 | One scenario, no modes: the Codex run does the work and commits under the repository's own instructions with the Git common directory and uv cache as writable roots; Neon relays, resumes and presents, and makes no Git write | answer-02; the command-line sandbox replaces the user's profile (item 2.3); one orchestrator (`CAP-DLV-delivery-roles` rule 3); challenger-02 #1, #2, #6-#10 |
| D11 | `global_eligible = true` on `orchestrate-codex` and the essential skills and subagents; explicit `--global` cutover | The global-scope decisions of `SPEC-dist-global-scope`; `SPEC-essential-package` |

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
