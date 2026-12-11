---
id: PLAN-dispatch-package
spec: SPEC-dispatch-package
---

# Technical Plan: `SPEC-dispatch-package` Cross-Agent Codex Dispatch Package and Global Tool Cutover Readiness

Target Docs Blueprint: `PROP-dispatch-package-target` (Living Spec targets for this plan and reconcile.md). Item numbers
such as "item 2.3" refer to the background list of `SPEC-dispatch-package` section 1.

## 1. Constitution & Invariant Review

- `ADR-keep-uv-run-as-the-agent-facing-devkit-invocation` (`uv run devkit` on every path) is superseded in part by
  `ADR-global-tool-dispatch-invocation`, promoted at handoff; the skill's `devkit codex` calls through the global
  tool's executable are its only exception. No other ADR, architecture `MUST` or capability rule changes.
- `ARCH-05-3-command-plugins` §2 ("Plugins run in the project environment") gains the sentence of
  `PROP-dispatch-package-target` section 2 that a plugin meant for use outside a project ships in the tool closure;
  this restates the accepted ADR and needs no new one.
- `ARCH-05-1-containers` dependency direction: `devkit-dispatch` depends on `devkit-core`, `devkit-cli`,
  `devkit-advisory` and `devkit-dist` and never on `devkit-agt` (as `devkit-viewer`).
- `ARCH-05-2-components`: one feature `codex` with layers `cli`, `usecases`, `services`, `models`; tests mirror
  source ownership under `tests/{unit,integration}`; bundle data under `bundles/` (a `data_roots` entry).
- `CAP-DIST-context-and-playbooks` (`uv run devkit` for every suggested invocation) stays true: `devkit codex`
  output suggests no devkit invocation (rule draft 12).
- `CAP-DLV-delivery-roles`, `CAP-DLV-delivery-workflows`, `CAP-WT-task-worktrees`: unchanged; the skill instructs the
  Codex run to act as the repository's own session agent (section 3.3).
- Write-scope correction of the handoff skeleton: its plan listed `packages/devkit/` and `packages/devkit-dist/` as
  excluded. `packages/devkit-dist/` stays untouched (no devkit-dist change, `ADR-global-tool-dispatch-invocation`).
  The `tool` variant test lives in `packages/devkit/tests/integration/package/test_selective_releases.py`, whose
  fixture must carry the new closure members or the variant is dropped from `install.commands`; that one test file
  is declared on Task T-01 (the proposal's owned `packages/` boundary excludes only the packages the Host payload
  names, and `packages/devkit/` is not one of them).

## 2. Architecture Overview & Impact

- New package `packages/devkit-dispatch` (`devkit_dispatch`, wheel `devkit-dispatch`, version `0.1.7` like the other
  content and plugin packages of the current line): entry points `devkit.commands` `codex` and `devkit.bundles`
  `orchestrate-codex`.
- `packages/devkit-essential`: `global_eligible = true` on ten assets (D11); no body change.
- Release tooling: `scripts/releases/install.py` `tool` variant; `scripts/_lib.sh` short name `dispatch`;
  `tests/e2e/smoke.sh` tool section.
- Workspace wiring: root `pyproject.toml` (`[tool.uv.sources]`, pyright paths, test paths), `uv.lock`,
  `.devkit/architecture.toml`.
- Living Spec and references: the targets of `PROP-dispatch-package-target`; `README.md`,
  `guides/install/bundle-recommendations.md`, `packages/devkit-dispatch/README.md`.
- New dependencies: none outside the workspace (`click` is already a workspace dependency).

Dependencies by deliverable: D1 to D7, D9 and D10 need neither prerequisite; the `tool` closure member
`devkit-essential` (D8) needs `SPEC-essential-package`; D11 and cutover step 3 need both, for the
`global_eligible` key and the explicit `--global` installation of `SPEC-dist-global-scope`. `depends_on` keeps both because the proposal lands as one unit.


## 3. Component & Interface Design

### 3.1 Package `packages/devkit-dispatch` (`devkit_dispatch`)

- **D1 Package shape** (new path `packages/devkit-dispatch/` under the owned `packages/`): runtime dependencies
  `click`, `devkit-core`, `devkit-cli`, `devkit-advisory` and `devkit-dist` at exact release pins
  (`ARCH-07-deployment`), as `devkit-viewer` does; no `devkit-agt` and no `devkit_agt` import (its own read-only Git
  helpers replace `gitutil.head_sha`). One feature `codex` with the layers it needs (`cli`, `usecases`, `services`,
  `models`; `ARCH-05-2-components`), declared in `.devkit/architecture.toml`. Development deviation (review-01): the
  external I/O (Codex process, Git fingerprint reads, models cache file, state directory and locks, raw log) moved
  into a `repositories` layer, because `ARCH-05-2-components` §1.2 gives repositories those operations. Entry points: `devkit.commands` `codex`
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
- **D6 Invocation (Q1)**: `ADR-global-tool-dispatch-invocation`. Outputs of `devkit codex` suggest no devkit
  invocation in `fix` fields, so `CAP-DIST-context-and-playbooks` stays true without a project.
- **D9 Writer lock**: the live-writer lock is an advisory file lock (`fcntl.flock`) held for the whole run, released
  by the kernel when the process ends; the recorded process ID is holder information only. This replaces the
  retired runner's create-then-write PID file, under which a concurrent reader could clear a fresh lock and two
  writers could start (`exec_stream.py:335-365`). Tests cover two concurrent acquisitions.


Implementation choices (within D1-D9):

- Advisory codes (D3): `CODEX_NOT_INSTALLED` (actor user), `CODEX_WRITER_ACTIVE`, `CODEX_TIMEOUT`, `CODEX_QUOTA`,
  `CODEX_AUTH` (actor user), `CODEX_FAILED`, `CODEX_MODEL_INVALID`, `CODEX_GIT_FAILED`; `ARGUMENT_INVALID` from
  `devkit.advisory` for the sandbox, `--add-dir` and effort refusals. Authentication gets its own code because its
  remedy (the user logs in) differs from a quota wait; the retired runner classified it inside its run error.
- Layers: `models` (errors, run result and status records), `services` (models cache and alias resolution, effort
  check, argument building, JSONL stream filter, writer lock and status store, fingerprint and read-only Git reads,
  timeout parsing), `usecases` (`BaseUseCase` subclasses for run, resume, status and fingerprint), `cli` (the click
  group on `devkit_dist.adapters.cli`).
- The Codex executable comes from `DEVKIT_CODEX_BIN` (default `codex` on `PATH`), the models cache from
  `DEVKIT_CODEX_MODELS_CACHE` (default `~/.codex/models_cache.json`), the state directory from
  `DEVKIT_CODEX_STATE_DIR` (default `<tempdir>/devkit-codex-<uid>`, created `0700`).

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
  skill stops with the install instruction. The skill calls no other devkit command (`ADR-global-tool-dispatch-invocation`).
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


## 4. Storage & State Management

- Run state (D5, D9): one lock file per workspace (keyed by a digest of the resolved `--cd`) or per resumed session ID,
  held with `fcntl.flock(LOCK_EX | LOCK_NB)` for the process lifetime, and one JSON status file per live run in the
  state directory, written atomically (temporary file and `os.replace`), owner-only. A status file whose lock is no
  longer held is stale and skipped by `status`.
- The status record holds process ID, workspace path, sandbox, model, effort, session ID, start and update times,
  event counts by type and the last item type and outcome; never prompt, command, output or message text.
- `--save-log <path>`: raw JSONL, created with mode `0600`; nothing else persists events.
- The datasheet (file names, JSON fields) is owned by `docs/development/reference/dispatch.md`; the behavior by
  CAP-DLV-codex-dispatch.

## 5. Error Handling & Edge Cases

- Argument refusals (sandbox, `--add-dir` with `read-only`, effort grammar) happen before any lock, process or
  `-c` value; the stub records no call.
- A non-object or unparseable event line is a `CODEX_FAILED` advisory, never a traceback; unknown event types are
  counted and otherwise ignored, so newer Codex events do not fail a run.
- The end-of-run fingerprint failure keeps the session ID and final message in the advisory's details.
- Quota and authentication are classified from error events and stderr as the retired runner did.
- No `fix` field names a devkit command (rule draft 12); fixes name Codex or user actions.

## 6. Verification & Test Plan

| Scenario | Proof |
| --- | --- |
| AC-01 to AC-13 | `packages/devkit-dispatch/tests/unit/` and `tests/integration/features/codex/` with a stub `codex` executable (`DEVKIT_CODEX_BIN`) and `DEVKIT_CODEX_STATE_DIR` under `tmp_path`; the 30 agentkit codex tests' behaviors ported |
| AC-08 race | an integration test starting two acquisitions from separate processes |
| AC-14 | `uv run devkit codex --help`; `uv run devkit rules check` (architecture and dependency rules) |
| AC-15 | `packages/devkit-dispatch/tests/integration/bundles/orchestrate_codex/` manifest and content test |
| AC-16 | `packages/devkit-essential/tests/integration/bundles/essential/` eligibility test |
| AC-17 | `packages/devkit/tests/integration/package/test_selective_releases.py`; `bash -n tests/e2e/smoke.sh`; `just smoke` where the turn can build wheels; `just test-dist` |
| Living Spec (`living-spec-draft`, no AC) | `uv run devkit rules check`; `uv run devkit docs show CAP-DLV-codex-dispatch` |

Project checks before the final report: lint (`just lint`), type checks (`just typecheck`), `just test-affected`
(no suppression of its full fallback), `just test-dist`, `uv run devkit rules check`, `uv run devkit sync --check`.

### Design, domain and operations assessment

- Design: no formal design document; the run, lock and status mechanism is specified by the capability rules and the
  reference datasheet (one owner each, section 4). Bounded reason: the mechanism is single-package and has no
  cross-component protocol.
- Domain: no domain document changes; "dispatch", "lead" and "Codex run" are skill vocabulary, not repository domain
  terms. Searched `docs/domain/` for "codex" and "dispatch": no hits to update.
- Operations: no operations document; the external cutover is a one-time user checklist (section 7), not a recurring
  procedure of this repository.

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


## 7. Post-Landing External Cutover (user checklist, outside devkit workers)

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


## 8. Planning Decisions

| ID | Decision | Deciding driver |
| --- | --- | --- |
| D1 | Plugin package without `devkit-agt`, one `codex` feature | `ARCH-05-1-containers` dependency direction; viewer precedent |
| D2 | Carry the four commands and options; `DEVKIT_CODEX_*` overrides | Success outcome 1; agentkit retires, so no alias |
| D3 | `CODEX_` advisory codes; effort grammar checked before `-c` | `ARCH-05-3-command-plugins` §3; unescaped TOML value (`exec_stream.py:768-769`) |
| D4 | Port the retired fingerprint with read-only Git reads and a coded Git error | Command parity; no skill consumer after the probe and currency check were dropped (challenger-03 #6, challenger-04 #1); a Git error yields no digest (challenger-01 #8) |
| D5 | Status without text; raw log opt-in and owner-only | Hard invariant: no secrets in logs or status |
| D6 | Global tool invocation, resolved once per run | `ADR-global-tool-dispatch-invocation`; challenger-01 #14 |
| D7 | Antigravity-only variant with a capability-based host guard in its text; user-invoked, no context prerequisite, globally eligible, no repository document IDs | answer-01 q3; no per-host asset filter exists (scout-06); `CAP-DIST-manifest-spec`, `CAP-DIST-content-packages`; challenger-02 #11 |
| D8 | Extend the existing `tool` variant; no catalog | One smoke path and form; per-tag notes (challenger-01 #10) |
| D9 | Kernel file lock for the writer | Two-writer race in the retired lock (challenger-01 #9) |
| D10 | One scenario, no modes: the Codex run does the work and commits under the repository's own instructions with the Git common directory and uv cache as writable roots; Neon relays, resumes and presents, and makes no Git write | answer-02; the command-line sandbox replaces the user's profile (item 2.3); one orchestrator (`CAP-DLV-delivery-roles` rule 3); challenger-02 #1, #2, #6-#10 |
| D11 | `global_eligible = true` on `orchestrate-codex` and the essential skills and subagents; explicit `--global` cutover | The global-scope decisions of `SPEC-dist-global-scope`; `SPEC-essential-package` |

