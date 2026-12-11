---
id: PROP-dispatch-package-target
title: Target Living Spec Structure for PROP-dispatch-package
status: draft
proposal: SPEC-dispatch-package
created_at: 2026-12-11
targets:
  - file: docs/capabilities/delivery/CAP-DLV-codex-dispatch.md
  - file: docs/architecture/ARCH-05-1-containers.md
  - file: docs/architecture/ARCH-05-3-command-plugins.md
  - file: docs/architecture/ARCH-07-deployment.md
  - file: docs/development/reference/README.md
  - file: docs/development/reference/dispatch.md
  - file: docs/architecture/ARCH-05-2-components.md
  - file: docs/architecture/ARCH-08-1-agent-output.md
  - file: docs/capabilities/distribution/CAP-DIST-essential-bundle.md
---

# [Blueprint] PROP-dispatch-package: Target Living Spec Structure

Planning decisions D1 to D11 of `proposal.md` section 3 and `ADR-global-tool-dispatch-invocation` drive these
drafts, folded with historical Git `834f62b4bb99bea5c55f9cb197f60bbe14f48400:docs/proposals/PROP-dispatch-package/envelopes/challenger-01.yaml`, `challenger-02.yaml` and the answers of historical Git `834f62b4bb99bea5c55f9cb197f60bbe14f48400:docs/proposals/PROP-dispatch-package/envelopes/answer-01.yaml`
as corrected by `answer-02.yaml`, and challenger rounds 3 and 4. Line numbers are at HEAD `535ebecf8`. Rule drafts 14 to 19 state D6, D7 and D10.

## 1. System Capabilities Plan (docs/capabilities/)

### New document CAP-DLV-codex-dispatch (`docs/capabilities/delivery/CAP-DLV-codex-dispatch.md`)

Frontmatter: `area: delivery`, `status: active` when Development writes it with its implementation, `entrypoints`
naming `packages/devkit-dispatch/src/devkit_dispatch/features/codex/cli/` and the `orchestrate-codex` `SKILL.md`.
Summary: "The devkit-dispatch plugin runs, resumes, inspects and fingerprints headless Codex CLI runs as `devkit
codex`, and its user-invoked `orchestrate-codex` skill lets a lead agent dispatch work to a Codex lead from the
user's global devkit tool."

Scope: In-Scope are the `devkit codex` commands, their state, outputs and errors, and the `orchestrate-codex` skill
for one scenario: an Antigravity lead that is the user's interface to a Codex run doing all the work, its commits
included. The skill ships as
an Antigravity variant only; Codex sees it through the shared `.agents/skills/` when Antigravity is selected, and its
text states the host requirement. Out-of-Scope: other lead consoles and routing between agents, SDD Host and worker contracts (`CAP-DLV-delivery-roles`, `CAP-DLV-delivery-workflows`), task
worktrees (`CAP-WT-task-worktrees`), bundle deployment and global sync (`CAP-DIST-content-packages` and the global
scope of `SPEC-dist-global-scope`), Codex CLI itself (external).

Rule drafts (section 3 of the new document):

1. **Run a headless Codex session**: WHEN `devkit codex run` is called with `--cd`, `--sandbox`, `--model` and
   `--effort` and a prompt from `--prompt` or stdin, the plugin MUST start one non-interactive Codex session in that
   directory with that sandbox, model and effort, and report its session ID, exit code, sandbox, model, effort,
   workspace fingerprint, error events and final message.
2. **No sandbox bypass**: IF `--sandbox` names a value other than `workspace-write` or `read-only`, or `--add-dir`
   is given with `read-only`, THEN the plugin MUST refuse it with `ARGUMENT_INVALID` and start no session.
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
9. **Workspace fingerprint**: WHEN `devkit codex fingerprint --cd <dir>` is called, or a run reports its
   fingerprint, the plugin MUST print a digest of HEAD (empty when unborn), the index and the working tree state,
   read without writing Git objects or optional locks, and `not-git` outside a Git repository.
10. **Fingerprint without a Git read**: IF a Git read the fingerprint needs fails, THEN the plugin MUST exit with a
    `CODEX_` Git error and print no digest.
11. **Coded failures**: IF the Codex executable is missing, the session times out, reports a quota or authentication
    failure, exits non-zero or emits an error event, THEN the plugin MUST exit with the matching `CODEX_` advisory and
    keep the session ID and error events in its output; IF the end-of-run fingerprint read fails, THEN the plugin
    MUST keep the session ID and final message beside the `CODEX_` Git error.
12. **No project-bound suggestions**: `devkit codex` output MUST NOT suggest a devkit invocation in a `fix` field.
13. **Raw log opt-in**: WHERE `--save-log <path>` is given, the plugin MUST write the unfiltered event stream to that
    path readable only by the owner, and write no raw event anywhere without it.
14. **Global tool invocation**: The `orchestrate-codex` skill MUST resolve the user's global devkit tool executable
    once from `uv tool dir --bin`, call `devkit codex` through that absolute path, call no other devkit command, and
    stop with the install instruction when it lacks the `codex` command.
15. **Work under the repository's instructions**: The skill MUST brief every Codex run to do the work under the
    repository's own agent instructions, to make only the commits those instructions or the user's request call
    for, never to push or publish, to run in `direct` mode where the repository's workflow offers execution modes,
    and to name the worktree and head holding its result.
16. **User decisions through the lead**: WHEN a Codex run ends its turn with a question, approval request, gate
    decision or refused operation for the user, the skill MUST present it to the user verbatim with its options and
    MUST resume the run only with the user's decision, never deciding it itself; for a refused operation no path
    grant resolves, it MUST resume only with the user's decision or report of the outcome, performed or declined.
17. **No workspace changes by the lead**: The skill MUST NOT edit files or write Git state in the dispatched
    workspace, and MUST present a run's result with the worktree and head the run named.
18. **Writable roots**: WHEN the skill launches or resumes a `workspace-write` run, it MUST add as writable roots the
    absolute Git common directory of `--cd` when `--cd` is in Git, the uv cache directory and every path the user
    granted earlier in that dispatch, and MUST add a further path only with the user's grant for that path.
19. **Antigravity host guard**: IF the skill cannot run a background command, wait for it and resume it, THEN the skill
    MUST stop with a host-mismatch report and dispatch nothing.

Interfaces (section 4): the four commands with their options, the repeatable `--add-dir` of `run` and `resume`
(`workspace-write` only) and `--format text|json`; environment overrides
`DEVKIT_CODEX_MODELS_CACHE`, `DEVKIT_CODEX_BIN`, `DEVKIT_CODEX_STATE_DIR`; the `CODEX_` codes and `ARGUMENT_INVALID`
with their actors; the JSON fields of a run, a status entry and a fingerprint; the bundle `orchestrate-codex`
(`invocation = "user"`, `context_prerequisite = false`, `global_eligible = true`, the global-eligibility key of `SPEC-dist-global-scope`, only `variants.antigravity`).

### Unaffected capabilities

- `CAP-DIST-context-and-playbooks` **Agent-facing invocation** (line 34): stays true; rule draft 12 keeps
  `devkit codex` from suggesting any devkit invocation, and skill prose may name a bare `devkit` command under the same
  rule. Its trace to `ADR-keep-uv-run-as-the-agent-facing-devkit-invocation` gains the partial superseder at handoff
  (docs/decisions repair only).
- `CAP-DIST-content-packages`, `CAP-DIST-manifest-spec`: the bundle follows the existing entry point, layout,
  invocation, variant and citation rules (lines 22-66 and 37-42, 171-183); no rule changes. Its `global_eligible`
  key and the explicit `--global` installation are drafted by `SPEC-dist-global-scope`.
- `CAP-DLV-delivery-roles`, `CAP-DLV-delivery-workflows`, `CAP-DLV-human-interaction`, `CAP-WT-task-worktrees`,
  `CAP-DLV-project-policy`: no SDD contract changes. In an `sdd` workspace the Codex run is the session's `direct`-mode
  Host and the one orchestrator of its activity, committing its own records (`CAP-DLV-delivery-roles` rule 3,
  `CAP-DLV-delivery-workflows` rule 18); the lead only relays user decisions as the one user channel and writes no
  Git state, so no refused operation is rerouted. The Git common directory, uv cache and any sibling worktree path
  are writable roots the user grants, the alternative to per-operation approval those rules already name; the brief
  asks for `direct` mode, so no Codex worker needs approvals `codex exec` rejects.
- `CAP-CLI-agent-cli-toolkit`, `CAP-ADV-agent-advisory-protocol`: the plugin uses their boundary and codes unchanged.

## 2. Architecture (docs/architecture/)

- `ARCH-05-1-containers`: add `PkgDispatch["packages/devkit-dispatch<br>(devkit-dispatch wheel, Codex dispatch
  plugin)"]` to the container diagram (lines 20-34) and a section "2.7 `devkit-dispatch` (`packages/devkit-dispatch`)"
  before the opt-in content packages (renumbering the later one): wheel, `devkit codex` CLI mounted through
  `devkit.commands`, the `orchestrate-codex` bundle, dependencies `devkit-core`, `devkit-cli`, `devkit-advisory`,
  `devkit-dist` and `click` with no `devkit-agt`, contracts CAP-DLV-codex-dispatch (planned) and the promoted
  `ADR-global-tool-dispatch-invocation`.
- `ARCH-05-3-command-plugins` §2, line 40: after "Plugins run in the project environment like every devkit command:
  `uv run devkit <name>`." add "A plugin meant for use outside a project (`devkit codex`) ships in the tool
  closure (`ARCH-07-deployment`), and its own skill calls the global tool's executable
  (`ADR-global-tool-dispatch-invocation`)."
- `ARCH-07-deployment` lines 99-104: the `tool` variant's form becomes `uv tool install <devkit-dist requirement>
  --with <devkit-agt requirement> --with <devkit-essential requirement> --with <devkit-dispatch requirement>`.
- Unaffected, searched for "plugin", "uv tool", "codex", "Host" and "worktree": `ARCH-05-2-components` (the new package
  follows the feature and layer rules; no rule changes), `ARCH-05-4-distribution-components` (projection hosts
  unchanged), `ARCH-04-1-ecosystem-boundaries` line 109 and `ARCH-04-2-delivery-policy` (Codex emulated worker
  execution and the one-Host model stay true: the Codex run is the one `direct`-mode Host and spawns no SDD worker), `ARCH-08-1-agent-output` (the plugin uses the
  standard boundary).

## 3. Reference and guides

- New `docs/development/reference/dispatch.md`: command syntax, options, environment overrides, JSON fields, state
  directory layout and the fingerprint inputs (the format the plugin reads back for locks and status is a datasheet
  here, not a capability rule).
- `docs/development/reference/README.md` table (lines 14-26): row `devkit_dispatch.features.codex | devkit-dispatch |
  `[Dispatch](dispatch.md)` | CAP-DLV-codex-dispatch`.
- Not Living Spec, written by Development (D11): `global_eligible = true` on the five skills of `essential:skills`
  and the five generic subagents of `essential:subagents` in the `devkit-essential` package of
  `SPEC-essential-package`, beside `orchestrate-codex` in this proposal's bundle.
- Not Living Spec, kept in step by Development: `README.md` (package list, module short names, install closure and
  tool-install note), `guides/install/bundle-recommendations.md` (an `orchestrate-codex` row: user-invoked, installed
  globally or with `devkit add orchestrate-codex`), `packages/devkit-dispatch/README.md`.

## 4. Development additions (review-01)

Code review round 1 found statements the delivered change makes false or leaves without an owner; Development added
these targets, which supersede the "unaffected" reasons above for the same documents:

- `ARCH-05-2-components` (review-01 #19): the package list, component diagram and module table gain
  `devkit_dispatch`.
- `ARCH-08-1-agent-output` §3 (review-01 #14): the Codex final message joins the listed free-text exceptions.
- `CAP-DIST-essential-bundle` (review-01 #6): the stale project-only scope exclusion is replaced and rule 16 states
  the global eligibility of D11.
- `ARCH-07-deployment` (review-01 #6): also the essential-root sentence, since the `tool` variant names
  `devkit-essential` as a root.
- `docs/development/reference/dispatch.md` (review-01 #7, #15): also the text sentinels, the full code table with
  `CODEX_STATE_INVALID`, the alias tie-break and the status order.
