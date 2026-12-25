---
id: CAP-DLV-codex-dispatch
title: "Headless Codex Dispatch"
summary: "The devkit-dispatch plugin runs, resumes, inspects and fingerprints headless Codex CLI runs as devkit codex, and its user-invoked orchestrate-codex skill lets a lead agent dispatch work to a Codex lead from the user's global devkit tool."
area: delivery
status: active
entrypoints:
  - extensions/devkit-dispatch/src/devkit_dispatch/features/codex/cli/app.py
  - extensions/devkit-dispatch/src/devkit_dispatch/bundles/orchestrate_codex/bundle/skills/orchestrate-codex/SKILL.md
  - extensions/devkit-dispatch/src/devkit_dispatch/features/codex/usecases/run.py
created_at: 2026-12-11
---

# [CAP-DLV-codex-dispatch] Headless Codex Dispatch

## 1. Summary

`devkit codex` starts, resumes, lists and fingerprints non-interactive Codex CLI sessions with coded advisories and a
filtered result, and the `orchestrate-codex` skill makes an Antigravity lead the user's interface to one Codex run
that does all the work, its commits included, through the user's global devkit tool
(`ADR-global-tool-dispatch-invocation`).

## 2. Scope & Boundary

- **In-Scope**: the `devkit codex` commands, their state, outputs and errors; the `orchestrate-codex` skill for one
  scenario: an Antigravity lead that is the user's interface to a Codex run doing all the work, its commits included.
  The skill ships as an Antigravity variant only; Codex sees it through the shared `.agents/skills/` when Antigravity
  is selected, and its text states the host requirement.
- **Out-of-Scope**:
  - Other lead consoles and routing between agents: deferred by the user.
  - SDD Host and worker contracts: `CAP-DLV-delivery-roles`, `CAP-DLV-delivery-workflows`.
  - Task worktrees: `CAP-WT-task-worktrees`.
  - Bundle deployment and global installation: `CAP-DIST-content-packages`, `CAP-DIST-global-scope`.
  - The Codex CLI itself: external.

## 3. Business Rules & Policies

1. **Run a headless Codex session**: WHEN `devkit codex run` is called with `--cd`, `--sandbox`, `--model` and
   `--effort` and a prompt from `--prompt` or stdin, the plugin MUST start one non-interactive Codex session in that
   directory with that sandbox, model and effort, and report its session ID, exit code, sandbox, model, effort,
   workspace fingerprint, error events and final message
   (`extensions/devkit-dispatch/tests/integration/features/codex/test_run.py`).
2. **Extra writable roots**: WHEN `run` or `resume` is called with `--sandbox workspace-write` and one or more
   `--add-dir`, the plugin MUST pass each to Codex as an absolute writable root, in the given order.
3. **No sandbox bypass**: IF `--sandbox` names a value other than `workspace-write` or `read-only`, or `--add-dir`
   is given with `read-only`, THEN the plugin MUST refuse it with `ARGUMENT_INVALID` and start no session.
4. **Resume a recorded session**: WHEN `devkit codex resume <session-id>` is called, the plugin MUST continue that
   session with the given prompt and options and report the same fields as a run.
5. **Model families**: WHEN `--model` names a family alias (`astra`, `luna`, `terra` or `sol`, case-insensitive,
   optional `-latest`), the plugin MUST resolve it to the newest listed model of that family in the Codex models
   cache (`extensions/devkit-dispatch/tests/unit/features/codex/services/test_models_cache.py`).
6. **Alias without a cache**: IF a Codex models cache file exists but cannot be read or holds no models list, or
   `--model` names a family alias and no cache file exists, or `--model` names a family alias for which a readable
   cache lists no model of that family, or `--model` names a concrete slug for which a readable cache with a
   non-empty list holds no entry, whatever its visibility, THEN the plugin MUST refuse it with `CODEX_MODEL_INVALID`
   and start no session; a concrete slug MUST run as given only when no cache file exists or the cache lists no
   model.
7. **Effort before launch**: IF `--effort` is not a lower-case word, or the models cache lists the model's supported
   levels and the effort is not one of them, THEN the plugin MUST refuse it with `ARGUMENT_INVALID` and start no
   session.
8. **One live writer per workspace**: WHILE a `workspace-write` session without Codex `--worktree`, or a resume of the
   same session, holds the writer lock of a workspace or session, the plugin MUST refuse a second one for it with
   `CODEX_WRITER_ACTIVE` naming the holder's process; the lock MUST be held exactly as long as its process lives, and
   `SIGTERM` or `SIGHUP` to that process MUST stop its Codex session before the lock is released
   (`extensions/devkit-dispatch/tests/integration/features/codex/test_live_runs.py`).
9. **Run status**: WHEN `devkit codex status` is called, the plugin MUST list each live run's process, workspace,
   sandbox, model, effort, session ID, start and update times, event counts and last item type and outcome, and MUST
   NOT store or print prompt text, commands, command output or message text
   (`extensions/devkit-dispatch/tests/integration/features/codex/test_live_runs.py`).
10. **Workspace fingerprint**: WHEN `devkit codex fingerprint --cd <dir>` is called, or a run reports its
    fingerprint, the plugin MUST print a digest of HEAD (empty when unborn), the index and the working tree state,
    read without writing Git objects or optional locks, and `not-git` outside a Git repository
    (`extensions/devkit-dispatch/tests/integration/features/codex/test_fingerprint.py`).
11. **Fingerprint without a Git read**: IF a Git read `devkit codex fingerprint` needs fails, THEN the plugin MUST
    exit with `CODEX_GIT_FAILED` and print no digest; IF the check whether `--cd` of `run` or `resume` is in a Git
    work tree fails other than by reporting no repository, THEN the plugin MUST refuse it with `CODEX_GIT_FAILED` and
    start no session.
12. **Coded failures**: IF the Codex executable is missing, the session times out, reports a quota or authentication
    failure, exits non-zero or emits an `error` or `turn.failed` event or a line that is not an event, THEN the
    plugin MUST exit with the matching `CODEX_` advisory and keep the session ID and error events in its output; IF
    the end-of-run fingerprint read of a run that otherwise succeeded fails, THEN the plugin MUST keep the session ID
    and final message beside `CODEX_GIT_FAILED`; a run failure MUST take precedence over `CODEX_GIT_FAILED`. A
    command item that exited non-zero inside a completed turn MUST NOT fail the run.
13. **No project-bound suggestions**: `devkit codex` output MUST NOT suggest a devkit invocation in a `fix` field.
14. **Raw log opt-in**: WHERE `--save-log <path>` is given, the plugin MUST write the unfiltered event stream to that
    path readable only by the owner, and write no raw event anywhere without it.
15. **Global tool invocation**: The `orchestrate-codex` skill MUST resolve the user's global devkit tool executable
    once from `uv tool dir --bin`, call `devkit codex` through that absolute path, call no other devkit command, and
    stop with the install instruction when it lacks the `codex` command
    (`extensions/devkit-dispatch/tests/integration/bundles/orchestrate_codex/test_orchestrate_codex_bundle.py`).
16. **Work under the repository's instructions**: The skill MUST brief every Codex run to do the work under the
    repository's own agent instructions, to make only the commits those instructions or the user's request call
    for, never to push or publish, to run in `direct` mode where the repository's workflow offers execution modes,
    and to name the worktree and head holding its result.
17. **User decisions through the lead**: WHEN a Codex run ends its turn with a question, approval request, gate
    decision or refused operation for the user, the skill MUST present it to the user verbatim with its options and
    MUST resume the run only with the user's decision, never deciding it itself; for a refused operation no path
    grant resolves, it MUST resume only with the user's decision or report of the outcome, performed or declined.
18. **No workspace changes by the lead**: The skill MUST NOT edit files or write Git state in the dispatched
    workspace, and MUST present a run's result with the worktree and head the run named.
19. **Writable roots**: WHEN the skill launches or resumes a `workspace-write` run, it MUST add as writable roots the
    absolute Git common directory of `--cd` when `--cd` is in Git, the uv cache directory and every path the user
    granted earlier in that dispatch, and MUST add a further path only with the user's grant for that path.
20. **Antigravity host guard**: IF the skill cannot run a background command, wait for it and resume it, THEN the
    skill MUST stop with a host-mismatch report and dispatch nothing.

## 4. Interfaces & Data Contracts

| Item | Contract |
| --- | --- |
| Commands | `devkit codex run --cd <dir> --model <slug-or-alias> --effort <level> [--sandbox workspace-write\|read-only] [--add-dir <dir>]... [--worktree] [--timeout <duration>] [--save-log <path>] [--prompt <text>]`; `devkit codex resume <session-id>` with the same options except `--worktree`; `devkit codex status [--cd <dir>]`; `devkit codex fingerprint --cd <dir>`; each with `--format text\|json` |
| Environment | `DEVKIT_CODEX_BIN` (Codex executable), `DEVKIT_CODEX_MODELS_CACHE` (models cache), `DEVKIT_CODEX_STATE_DIR` (state directory) |
| Errors | `ARGUMENT_INVALID`, `CODEX_NOT_INSTALLED`, `CODEX_MODEL_INVALID`, `CODEX_WRITER_ACTIVE`, `CODEX_STATE_INVALID`, `CODEX_GIT_FAILED` (exit `2`, before a session starts; `CODEX_GIT_FAILED` also after a run result whose end-of-run fingerprint failed); `CODEX_TIMEOUT`, `CODEX_QUOTA`, `CODEX_AUTH`, `CODEX_FAILED` (exit `1`, after the run result) |
| Run result | `session_id`, `exit_code`, `sandbox`, `model`, `effort`, `workspace`, `workspace_fingerprint`, `timed_out`, `saved_log`, `error_events`, `stderr`, `final_message`, `errors` |
| Status entry | `pid`, `workspace`, `sandbox`, `model`, `effort`, `session_id`, `started_at`, `updated_at`, `event_counts`, `last_event`, `last_item`, `last_item_outcome` |
| Fingerprint | `workspace`, `fingerprint` (`sha256:<16 hex>` or `not-git`) |
| Bundle | `orchestrate-codex` in `devkit-dispatch`: one skill, `invocation = "user"`, `context_prerequisite = false`, `global_eligible = true`, only `variants.antigravity` |

Options, sentinel lines, the state directory layout and the fingerprint inputs are listed in the
[dispatch reference](../../../reference/development/reference/dispatch.md).
