---
id: PROP-dispatch-package-target
title: Target Living Spec Structure for PROP-dispatch-package
status: draft
proposal: PROP-dispatch-package
created_at: 2026-12-11
targets:
  - file: docs/capabilities/delivery/CAP-DLV-codex-dispatch.md
  - file: docs/architecture/ARCH-05-1-containers.md
  - file: docs/architecture/ARCH-05-3-command-plugins.md
  - file: docs/architecture/ARCH-07-deployment.md
  - file: docs/development/reference/README.md
  - file: docs/development/reference/dispatch.md
---

# [Blueprint] PROP-dispatch-package: Target Living Spec Structure

Planning decisions D1 to D11 of `proposal.md` section 3 and `PADR-global-tool-dispatch-invocation` drive these
drafts, folded with `envelopes/challenger-01.yaml` and the answers of `envelopes/answer-01.yaml`. Line numbers are at
HEAD `535ebecf8`. Rule drafts 15 to 18 state D10 and D11; rule draft 18 changes if q4 of turn 2 widens SDD write
dispatch.

## 1. System Capabilities Plan (docs/capabilities/)

### New document CAP-DLV-codex-dispatch (`docs/capabilities/delivery/CAP-DLV-codex-dispatch.md`)

Frontmatter: `area: delivery`, `status: active` when Development writes it with its implementation, `entrypoints`
naming `packages/devkit-dispatch/src/devkit_dispatch/features/codex/cli/` and the `orchestrate-codex` `SKILL.md`.
Summary: "The devkit-dispatch plugin runs, resumes, inspects and fingerprints headless Codex CLI runs as `devkit
codex`, and its user-invoked `orchestrate-codex` skill lets a lead agent dispatch work to a Codex lead from the
user's global devkit tool."

Scope: In-Scope are the `devkit codex` commands, their state, outputs and errors, and the `orchestrate-codex` skill
for one scenario: an Antigravity lead that relays between the user and a Codex run doing the work. The skill ships as
an Antigravity variant only; Codex sees it through the shared `.agents/skills/` when Antigravity is selected, and its
text states the host requirement. Out-of-Scope: other lead consoles and routing between agents, SDD Host and worker contracts (`CAP-DLV-delivery-roles`, `CAP-DLV-delivery-workflows`), task
worktrees (`CAP-WT-task-worktrees`), bundle deployment and global sync (`CAP-DIST-content-packages` and the global
scope of `PROP-dist-global-scope`), Codex CLI itself (external).

Rule drafts (section 3 of the new document):

1. **Run a headless Codex session**: WHEN `devkit codex run` is called with `--cd`, `--sandbox`, `--model` and
   `--effort` and a prompt from `--prompt` or stdin, the plugin MUST start one non-interactive Codex session in that
   directory with that sandbox, model and effort, and report its session ID, exit code, sandbox, model, effort,
   workspace fingerprint, error events and final message.
2. **No sandbox bypass**: IF `--sandbox` names a value other than `workspace-write` or `read-only`, THEN the plugin
   MUST refuse it with `ARGUMENT_INVALID` and start no session.
3. **Resume a recorded session**: WHEN `devkit codex resume <session-id>` is called, the plugin MUST continue that
   session with the given prompt and options and report the same fields as a run.
4. **Model families**: WHEN `--model` names a family alias (`astra`, `luna`, `terra` or `sol`, case-insensitive,
   optional `-latest`), the plugin MUST resolve it to the newest listed model of that family in the Codex models
   cache.
5. **Alias without a cache**: IF `--model` names a family alias and no Codex models cache is readable, THEN the
   plugin MUST refuse the alias with a `CODEX_` model error and start no session.
6. **Effort before launch**: IF `--effort` is not a lower-case word, or the models cache lists the model's supported
   levels and the effort is not one of them, THEN the plugin MUST refuse it with `ARGUMENT_INVALID` and start no
   session.
7. **One live writer per workspace**: WHILE a `workspace-write` session without Codex `--worktree`, or a resume of the
   same session, holds the writer lock of a workspace or session, the plugin MUST refuse a second one for it with
   `CODEX_WRITER_ACTIVE` naming the holder's process; the lock MUST be held exactly as long as its process lives.
8. **Run status**: WHEN `devkit codex status` is called, the plugin MUST list each live run's process, workspace,
   sandbox, model, effort, session ID, start and update times, event counts and last item type and outcome, and MUST
   NOT store or print prompt text, commands or command output.
9. **Staging-independent fingerprint**: WHEN `devkit codex fingerprint --cd <dir>` is called, or a run reports its
   fingerprint, the plugin MUST print a digest of HEAD and of the path, mode and content of every path whose working
   tree state differs from HEAD, untracked non-ignored paths included, such that staging or unstaging alone never
   changes it, and `not-git` outside a Git repository.
10. **Fingerprint without a Git read**: IF a Git read the fingerprint needs fails, THEN the plugin MUST exit with a
    `CODEX_` Git error and print no digest.
11. **Coded failures**: IF the Codex executable is missing, the session times out, reports a quota or authentication
    failure, exits non-zero or emits an error event, THEN the plugin MUST exit with the matching `CODEX_` advisory and
    keep the session ID and error events in its output.
12. **No project-bound suggestions**: `devkit codex` output MUST NOT suggest a devkit invocation in a `fix` field.
13. **Raw log opt-in**: WHERE `--save-log <path>` is given, the plugin MUST write the unfiltered event stream to that
    path readable only by the owner, and write no raw event anywhere without it.
14. **Global tool invocation**: The `orchestrate-codex` skill MUST resolve the user's global devkit tool executable
    once from `uv tool dir --bin`, call `devkit codex` through that absolute path, and stop with the install
    instruction when it lacks the `codex` command.
15. **Mode detection**: Before dispatch, the skill MUST decide its mode from `.devkit/config.toml` at the Git top level
    of `--cd` (or `--cd` outside Git) and the configured development approach, never from a parent directory, and
    MUST state the mode it detected.
16. **No commits by the Codex run**: The skill MUST brief every Codex run with a Git boundary of no commit, push or
    publish, and MUST leave any commit the user authorized to the lead session after acceptance.
17. **Accept by fingerprint and verification**: WHEN a dispatched run returns, the skill MUST accept its result only
    after comparing the workspace fingerprint and running a read-only verification run.
18. **SDD write dispatch at session depth**: WHILE the mode is `sdd` and the dispatch needs `workspace-write`, the
    skill MUST brief the Codex run to classify the task by the repository's spec guidance before any change and to
    stop with its classification, changing nothing, when the depth is `spec` or `proposal`.
19. **Antigravity host guard**: IF the skill runs outside Antigravity, or its Antigravity tools for background
    commands and subagents are unavailable, THEN the skill MUST stop with a host-mismatch report and dispatch nothing.

Interfaces (section 4): the four commands with their options and `--format text|json`; environment overrides
`DEVKIT_CODEX_MODELS_CACHE`, `DEVKIT_CODEX_BIN`, `DEVKIT_CODEX_STATE_DIR`; the `CODEX_` codes and `ARGUMENT_INVALID`
with their actors; the JSON fields of a run, a status entry and a fingerprint; the bundle `orchestrate-codex`
(`invocation = "user"`, `context_prerequisite = false`).

### Unaffected capabilities

- `CAP-DIST-context-and-playbooks` **Agent-facing invocation** (line 34): stays true; rule draft 12 keeps
  `devkit codex` from suggesting any devkit invocation, and skill prose may name a bare `devkit` command under the same
  rule. Its trace to `ADR-keep-uv-run-as-the-agent-facing-devkit-invocation` gains the partial superseder at handoff
  (docs/decisions repair only).
- `CAP-DIST-content-packages`, `CAP-DIST-manifest-spec`: the bundle follows the existing entry point, layout,
  invocation and citation rules (lines 22-66 and 37-42, 179-183); no rule changes.
- `CAP-DLV-delivery-roles`, `CAP-DLV-delivery-workflows`, `CAP-DLV-human-interaction`, `CAP-WT-task-worktrees`,
  `CAP-DLV-project-policy`: no SDD contract changes. In an `sdd` workspace the Codex run does only `session` work,
  which writes no Unit, records or worktree (`CAP-DLV-project-policy` Git policy levels), and stops at `spec` or
  `proposal` depth; it never attempts a commit, so no refused Git step is rerouted. Handing refused Git steps of a
  deeper activity to the lead session would change `CAP-DLV-delivery-roles` rule 3, `CAP-DLV-delivery-workflows`
  rule 18 and the spec bundle's completion reference, and is q4.
- `CAP-CLI-agent-cli-toolkit`, `CAP-ADV-agent-advisory-protocol`: the plugin uses their boundary and codes unchanged.

## 2. Architecture (docs/architecture/)

- `ARCH-05-1-containers`: add `PkgDispatch["packages/devkit-dispatch<br>(devkit-dispatch wheel, Codex dispatch
  plugin)"]` to the container diagram (lines 20-34) and a section "2.7 `devkit-dispatch` (`packages/devkit-dispatch`)"
  before the opt-in content packages (renumbering the later one): wheel, `devkit codex` CLI mounted through
  `devkit.commands`, the `orchestrate-codex` bundle, dependencies `devkit-core`, `devkit-cli`, `devkit-advisory`,
  `devkit-dist` and `click` with no `devkit-agt`, contracts CAP-DLV-codex-dispatch (planned) and the promoted
  `PADR-global-tool-dispatch-invocation`.
- `ARCH-05-3-command-plugins` §2, line 40: after "Plugins run in the project environment like every devkit command:
  `uv run devkit <name>`." add "A plugin meant for use outside a project (`devkit codex`) ships in the tool
  closure (`ARCH-07-deployment`), and its own skill calls the global tool's executable
  (`PADR-global-tool-dispatch-invocation`)."
- `ARCH-07-deployment` lines 99-104: the `tool` variant's form becomes `uv tool install <devkit-dist requirement>
  --with <devkit-agt requirement> --with <devkit-essential requirement> --with <devkit-dispatch requirement>`.
- Unaffected, searched for "plugin", "uv tool", "codex", "Host" and "worktree": `ARCH-05-2-components` (the new package
  follows the feature and layer rules; no rule changes), `ARCH-05-4-distribution-components` (projection hosts
  unchanged), `ARCH-04-1-ecosystem-boundaries` line 109 and `ARCH-04-2-delivery-policy` (Codex emulated worker
  execution and the one-Host model stay true: the Codex run is no SDD Host or worker), `ARCH-08-1-agent-output` (the plugin uses the
  standard boundary).

## 3. Reference and guides

- New `docs/development/reference/dispatch.md`: command syntax, options, environment overrides, JSON fields, state
  directory layout and the fingerprint inputs (the format the plugin reads back for locks and status is a datasheet
  here, not a capability rule).
- `docs/development/reference/README.md` table (lines 14-26): row `devkit_dispatch.features.codex | devkit-dispatch |
  `[Dispatch](dispatch.md)` | CAP-DLV-codex-dispatch`.
- Not Living Spec, kept in step by Development: `README.md` (package list, module short names, install closure and
  tool-install note), `guides/install/bundle-recommendations.md` (an `orchestrate-codex` row: user-invoked, installed
  globally or with `devkit add orchestrate-codex`), `packages/devkit-dispatch/README.md`.
