---
id: SPEC-dispatch-package
title: Cross-Agent Codex Dispatch Package and Global Tool Cutover Readiness
summary: Add devkit-dispatch with the devkit codex streaming CLI plugin, an orchestrate-codex bundle that runs from the global devkit tool, and the extended global uv tool release closure enabling ../setup-scripts agentkit retirement.
status: completed
created: 2026-12-11
depends_on:
  - SPEC-essential-package
  - SPEC-dist-global-scope
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-dispatch-package] Cross-Agent Codex Dispatch Package and Global Tool Cutover Readiness

## 1. Problem Statement & Motivation

Handed off from proposal PROP-dispatch-package on 2026-12-11.
- **Preserved Materials**: `docs/materials/2026-12/20261211-dispatch-package`
- Target Docs Blueprint: `PROP-dispatch-package-target` (Living Spec targets for this plan and reconcile.md)
- Decision: `ADR-global-tool-dispatch-invocation` (promoted at handoff).

### Background & Hypothesis

Cross-agent orchestration between Antigravity (Gemini, the lead console "Neon") and Codex CLI lives in
`../setup-scripts` (`tools/agentkit` and `modules/agents/skills/orchestrate-codex`), outside devkit governance, tests
and distribution. Evidence below is rechecked at worktree HEAD `535ebecf8` and in the external checkouts on 2026-12-11
(historical Git `834f62b4bb99bea5c55f9cb197f60bbe14f48400:docs/proposals/PROP-dispatch-package/envelopes/scout-01.yaml` to `scout-04.yaml`, `docs/materials/2026-12/20261211-dispatch-package/20261211-dispatch-package-moonshot.md`).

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
   and the agent asset consolidation milestone.

**Hypothesis**: A `packages/devkit-dispatch` plugin carrying the Codex runner as `devkit codex`, an `orchestrate-codex`
bundle that calls it through the user's global devkit tool, and the existing `tool` release closure extended with it
let `../setup-scripts` and `../../config/cli-tools.yaml` retire `agentkit` in a post-landing external cutover. The
skill covers one scenario (answer-02, correcting answer-01 q1): an Antigravity lead (Neon) is only the user's
interface, and a Codex run launched with the Git common directory as a writable root does all the work, its commits
included, under the repository's own agent instructions (section 3.3).

## 2. User Stories

- **US-1**: As a developer driving work from Antigravity, I want the lead agent (Neon) to dispatch a request to a
  headless Codex run that does all the work and its own commits under the repository's instructions, so that I keep
  one conversation while Codex works with the Git metadata and uv cache it needs.
- **US-2**: As an agent calling Codex headlessly, I want `devkit codex run|resume|status|fingerprint` with coded
  advisories and `--format json`, so that I can launch, resume and inspect runs without parsing a raw event stream.
- **US-3**: As the maintainer of `../setup-scripts`, I want the global devkit tool closure to carry the dispatch plugin,
  the essential assets and a globally eligible `orchestrate-codex`, so that `agentkit` can retire in an external
  cutover.

## 3. Non-Goals

1. **Scope Excluded**: extracting `devkit-essential` bundles (`SPEC-essential-package`) or changing the user-global
   distribution scope (`SPEC-dist-global-scope`).
2. **Scope Excluded**: changing devkit-dist command lookup, `HARNESS_COMMANDS` or the spec bundle's Host and worker
   contracts: no SDD Host redesign, separate-process SDD worker, orchestrated mode for the Codex run or
   `spec-delegate` change.
3. **Scope Excluded**: lead consoles other than Antigravity (Claude Code, Codex) and routing between agents; the user
   deferred them.
4. **Scope Excluded**: modifying `../setup-scripts` or `../../config/cli-tools.yaml` in a devkit Development turn; the
   cutover is a user checklist (plan.md, section 7).
5. **Scope Excluded**: porting `polish-doc`, headless `agy`, the agentkit commit, handoff and scratch subsystems,
   `CodexClient` of `agentkit handoff work`, the clipboard helpers, the retired skill's `references/acceptance.md`
   probe flow and `references/moonshot.md` scenario.
6. **Scope Excluded**: a dispatch ticket, event ledger or compatibility shim for `agentkit` flags or `AGENTKIT_*`
   variables.
7. **Scope Excluded**: probing the unverified Codex premises of item 2.3 before landing; a failure found in use is
   fixed later.

## 4. Acceptance Criteria & Behavioral Contracts

All `devkit codex` scenarios run against a stub `codex` executable named by `DEVKIT_CODEX_BIN`; no test calls the
real Codex service or writes into the real home directory.

### [AC-01] Run a headless Codex session
- **Given** a Git workspace, a stub Codex that emits a session start, an agent message and a turn completion, and a
  models cache naming a concrete model slug
- **When** `devkit codex run --cd <workspace> --sandbox workspace-write --model <slug> --effort high --prompt "x"
  --format json` runs
- **Then** it exits `0`, the stub receives one `codex exec` call with `--cd <workspace>`, `--sandbox
  workspace-write`, the model slug and a `model_reasoning_effort="high"` configuration value, and the JSON names the
  session ID, exit code, sandbox, model, effort, workspace fingerprint, an empty error list and the final message;
  the prompt read from stdin when `--prompt` is omitted gives the same call.

### [AC-02] Extra writable roots
- **Given** the stub of AC-01
- **When** `run` or `resume` is called with `--sandbox workspace-write --add-dir <a> --add-dir <b>`
- **Then** the stub receives `--add-dir <a>` and `--add-dir <b>` as absolute paths, in that order.

### [AC-03] No sandbox bypass
- **Given** the stub of AC-01
- **When** `run` is called with `--sandbox danger-full-access`, or with `--sandbox read-only --add-dir <a>`
- **Then** it exits `2` with `ARGUMENT_INVALID` and the stub records no invocation.

### [AC-04] Resume a recorded session
- **Given** a session ID the stub accepts
- **When** `devkit codex resume <session-id> --cd <workspace> --model <slug> --effort high --prompt "y" --format json`
  runs
- **Then** the stub receives `codex exec resume <session-id>` with the same sandbox, model and effort arguments as a
  run, and the JSON carries the same fields as AC-01.

### [AC-05] Model family aliases
- **Given** a models cache listing two models of the `luna` family
- **When** `--model luna`, `--model LUNA` or `--model luna-latest` is given
- **Then** the stub receives the newest listed `luna` slug.

### [AC-06] Alias without a cache, invalid cache or model
- **Given** `DEVKIT_CODEX_MODELS_CACHE` names a missing file, or a file whose JSON shape is not a models list
- **When** `run` is called with `--model astra`
- **Then** it exits non-zero with `CODEX_MODEL_INVALID` and the stub records no invocation; a concrete slug with no
  cache runs as given.

### [AC-07] Effort grammar before launch
- **Given** the stub of AC-01
- **When** `--effort` is `High`, `x"y` or empty, or the cache lists the model's levels and `--effort` names another
- **Then** it exits `2` with `ARGUMENT_INVALID` before any `-c` value is built, and the stub records no invocation.

### [AC-08] One live writer per workspace
- **Given** a `workspace-write` run of a workspace (or a resume of a session) holding its writer lock
- **When** a second `workspace-write` run of the same workspace (or resume of the same session) starts, including two
  acquisitions racing from separate processes
- **Then** exactly one holds the lock and the other exits with `CODEX_WRITER_ACTIVE` naming the holder's process ID;
  after the holder's process ends, without cleanup, a new run acquires the lock; a `read-only` run or a run with
  Codex `--worktree` takes no workspace lock.

### [AC-09] Run status without text
- **Given** one live run that has processed agent message and command events
- **When** `devkit codex status --format json` runs
- **Then** it lists that run's process, workspace, sandbox, model, effort, session ID, start and update times, event
  counts and last item type and outcome, the status file under `DEVKIT_CODEX_STATE_DIR` holds no prompt text, command
  text, command output or message text, and a run whose process ended is not listed.

### [AC-10] Workspace fingerprint
- **Given** a Git workspace with a commit, a staged change and an unstaged change; an unborn repository; and a
  directory outside Git
- **When** `devkit codex fingerprint --cd <dir>` runs for each
- **Then** the digest changes when HEAD, the index or the working tree changes, the unborn repository yields a digest
  with an empty HEAD input, the directory outside Git prints `not-git`, and no run creates a Git object or an
  `index.lock`.

### [AC-11] Fingerprint without a Git read
- **Given** a Git workspace where a Git read the fingerprint needs fails
- **When** `devkit codex fingerprint --cd <dir>` runs, or a run reaches its end-of-run fingerprint
- **Then** `fingerprint` exits non-zero with `CODEX_GIT_FAILED` and prints no digest, and the run keeps its session ID
  and final message beside `CODEX_GIT_FAILED`.

### [AC-12] Coded Codex failures
- **Given** a missing Codex executable, a run exceeding `--timeout`, a stub that reports a quota error, an
  authentication error, a non-zero exit, an error event, or an unknown event line
- **When** `run` is called
- **Then** it exits with `CODEX_NOT_INSTALLED`, `CODEX_TIMEOUT`, `CODEX_QUOTA`, `CODEX_AUTH` or `CODEX_FAILED`
  respectively, keeps the session ID and error events in its output where Codex emitted them, never prints a
  traceback, and suggests no devkit invocation in any `fix` field.

### [AC-13] Raw log opt-in
- **Given** the stub of AC-01
- **When** `run` is called with `--save-log <path>`, and again without it
- **Then** the unfiltered event stream is written to `<path>` with owner-only permissions (`0600`), and without the
  option no raw event is written anywhere.

### [AC-14] Plugin package and command mount
- **Given** the workspace with `devkit-dispatch` installed
- **When** `uv run devkit codex --help` runs, and `uv run devkit rules check` checks the repository
- **Then** the group lists `run`, `resume`, `status` and `fingerprint`; the package depends on `devkit-core`,
  `devkit-cli`, `devkit-advisory`, `devkit-dist` and `click` at exact pins and imports no `devkit_agt`; its feature
  `codex` is declared in `.devkit/architecture.toml`; the rules report no violation.

### [AC-15] orchestrate-codex bundle content
- **Given** the `orchestrate-codex` bundle of `devkit-dispatch`
- **When** its manifest is read and its shipped `SKILL.md` is checked by the bundle-content test
- **Then** the manifest validates with one skill asset carrying only `variants.antigravity`, `invocation = "user"`,
  `context_prerequisite = false` and `global_eligible = true`; the text holds the host guard, the `uv tool dir --bin`
  preflight with no other devkit command, `--add-dir` for the Git common directory and `uv cache dir` on launch and
  resume, the verbatim relay and resume of user decisions, no file edit or Git write by the lead, the review sentence,
  `direct` mode where modes exist, no `--worktree`, no push or publish, and cites no document ID of this repository.

### [AC-16] Global eligibility of the essential assets
- **Given** the `essential` bundle
- **When** its manifest is read
- **Then** the five skills of `essential:skills` and the five subagents of `essential:subagents` declare
  `global_eligible = true`, the `orchestration` document declares no such key, and each marked body works without
  `.devkit/` or a project document (a conditional mention is allowed).

### [AC-17] Release tool closure and smoke
- **Given** the release installation variants
- **When** the `tool` variant command is generated and `tests/e2e/smoke.sh` installs the built wheels as a uv tool
- **Then** the `tool` command installs `devkit-dist` with `devkit-agt`, `devkit-essential` and `devkit-dispatch`, the
  installed tool serves `devkit codex --help` from a directory without devkit and lists the `orchestrate-codex`
  bundle, and `just test-dist` still passes without `devkit-agt`.

The Living Spec reflection (CAP-DLV-codex-dispatch with rule drafts 1-19 of `PROP-dispatch-package-target`, the
architecture and reference targets, and the rule-ID repair of the ADRs promoted at handoff) is verified at the
`living-spec-draft` stage through `reconcile.md`, not by a task.
