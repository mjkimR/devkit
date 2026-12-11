# devkit-dispatch

Cross-agent dispatch for devkit. It mounts `devkit codex` under the `devkit` command line, a headless runner for the
Codex CLI, and ships the user-invoked `orchestrate-codex` bundle, which lets a lead agent dispatch work to a Codex run
from the user's global devkit tool.

```sh
devkit codex run --cd . --sandbox workspace-write --model luna --effort high --prompt "..."
devkit codex resume <session-id> --cd . --model gpt-6-luna --effort high < follow-up.txt
devkit codex status
devkit codex fingerprint --cd .
```

## `devkit codex`

- `run` starts one `codex exec --json` session in `--cd` and prints its filtered result: session ID, exit code,
  sandbox, model, effort, workspace fingerprint, error events and the final agent message. Command output and
  intermediate messages are dropped as they stream by; a command that exits non-zero is part of the work, not a run
  failure. `resume <session-id>` continues a recorded session with the
  same options (no `--worktree`). The prompt is `--prompt`, else standard input.
- `--sandbox` is `workspace-write` (default) or `read-only`; no bypass value is accepted. `--add-dir <dir>`
  (repeatable, `workspace-write` only) is passed to Codex as an absolute extra writable root, in order.
- `--model` is a slug or a family alias (`astra`, `luna`, `terra`, `sol`, any case, optional `-latest`), resolved to
  the newest listed model of the family in the Codex models cache. `--effort` is one lower-case word, checked against
  the model's levels when the cache lists them, before any Codex configuration value is built.
- `--worktree` passes Codex's own managed worktree; `--timeout` stops the run (exit `124`); `--save-log <path>` also
  writes the raw, unredacted event stream to `<path>` with mode `0600`. Without it no raw event is written anywhere.
- `status` lists the live runs of the current user: process, workspace, sandbox, model, effort, session ID, start and
  update times, event counts and the last item's type and outcome; never prompt, command, output or message text.
- `fingerprint` prints a digest of HEAD (empty when unborn), the index and the working tree, read without writing Git
  objects or locks, and `not-git` outside Git.

Every command takes `--format text|json`. Text output is sentinel lines (`[CODEX_RUN: ...]`,
`[CODEX_ERROR_EVENT: ...]`, `[CODEX_FINAL_MESSAGE: - lines=<n>]` followed by the message's `<n>` lines, `[CODEX_STATUS: ...]`,
`[CODEX_FINGERPRINT: ...]`). A run that started and failed prints its result, then its advisory.

| Code | Exit | When |
| --- | --- | --- |
| `ARGUMENT_INVALID` | 2 | sandbox bypass, `--add-dir` with `read-only`, effort grammar or level, empty prompt, bad `--timeout`, `--cd` or session ID |
| `CODEX_NOT_INSTALLED` | 2 | the Codex executable is missing (actor user) |
| `CODEX_MODEL_INVALID` | 2 | unreadable or malformed models cache, alias without a cache, unlisted model |
| `CODEX_WRITER_ACTIVE` | 2 | another live `workspace-write` run of the workspace, or a resume of the session, holds the writer lock |
| `CODEX_STATE_INVALID` | 2 | the state directory cannot be created or is not private |
| `CODEX_GIT_FAILED` | 2 | a Git read the fingerprint needs failed; no digest is printed (a run keeps its session ID and final message) |
| `CODEX_TIMEOUT` | 1 | the run exceeded `--timeout` |
| `CODEX_QUOTA` | 1 | Codex reported a quota or rate limit |
| `CODEX_AUTH` | 1 | Codex reported an authentication failure (actor user) |
| `CODEX_FAILED` | 1 | Codex exited non-zero, emitted an `error` or `turn.failed` event, or wrote a line that is not a JSON object |

No `[FIX]` names a devkit command: the commands run outside any devkit project.

## Environment and state

| Variable | Default |
| --- | --- |
| `DEVKIT_CODEX_BIN` | `codex` on `PATH` |
| `DEVKIT_CODEX_MODELS_CACHE` | `~/.codex/models_cache.json` |
| `DEVKIT_CODEX_STATE_DIR` | `<tempdir>/devkit-codex-<uid>`, created `0700` |

A `workspace-write` run without `--worktree` holds a kernel file lock (`fcntl.flock`) per resolved workspace, and a
resume one per session ID, for its whole life; the kernel releases it when the process ends. `read-only` and
`--worktree` runs take no workspace lock. Each live run keeps a lock and a status file in the state directory; a
status file whose lock is no longer held is stale and skipped.

## Install

The command is meant for use outside a project, so it ships in the global tool closure: the `tool` release variant
installs `devkit-dist` with `devkit-agt`, `devkit-essential` and `devkit-dispatch`. The `orchestrate-codex` bundle
calls `devkit codex` through that tool's executable.

## Layout

- `src/devkit_dispatch/features/codex/`: `cli/app.py` is the click group; `usecases/` holds run (and resume),
  status and fingerprint; `services/` holds model resolution, argument checks and the `codex exec` command line and
  the event stream filter; `repositories/` holds the external reads and writes: the models cache file, the state
  directory and locks, the read-only Git fingerprint, the Codex process and the raw log; `models/` holds the errors,
  the run request and result and the status record.
- `src/devkit_dispatch/bundles/orchestrate_codex/`: the `orchestrate-codex` bundle.
- `tests/`: unit tests per service and integration tests that drive the commands against a stub Codex executable
  (`tests/support/dispatchsupport/`); no test calls the real Codex service.
