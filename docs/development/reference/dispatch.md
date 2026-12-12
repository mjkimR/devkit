# devkit_dispatch.features.codex

`devkit codex` runs, resumes, lists and fingerprints headless Codex CLI sessions. It ships in the `devkit-dispatch`
wheel and is meant for use outside a project, from the user's global devkit tool. Semantics: `CAP-DLV-codex-dispatch`;
invocation form: `ADR-global-tool-dispatch-invocation`.

## Usage

```bash
devkit codex run --cd /src/app --sandbox workspace-write --model luna --effort high --prompt "Fix the failing test"
devkit codex run --cd /src/app --model gpt-6-luna --effort high --add-dir "$(git -C /src/app rev-parse --path-format=absolute --git-common-dir)" < brief.txt
devkit codex resume 019a-session --cd /src/app --model gpt-6-luna --effort high --prompt "The user chose option b"
devkit codex status --format json
devkit codex fingerprint --cd /src/app
```

`devkit codex status` lists all live runs for the current user. Use `devkit codex status --cd /src/app` to
list only runs in that workspace.

`run` and `resume` options:

| Option | Meaning |
| --- | --- |
| `--cd <dir>` | Workspace directory (required); resolved to an absolute path |
| `--sandbox workspace-write\|read-only` | Codex sandbox, default `workspace-write`; any other value is `ARGUMENT_INVALID` |
| `--model <slug-or-alias>` | Model slug, or a family alias `astra`, `luna`, `terra`, `sol` (any case, optional `-latest`) resolved to the newest listed model of the family: highest `gpt-<version>-<family>` version, then lowest `priority`, then the lexically first slug |
| `--effort <level>` | Reasoning effort, `[a-z]+`; checked against the model's `supported_reasoning_levels` when the cache lists any; passed as `-c model_reasoning_effort="<level>"` |
| `--add-dir <dir>` | Extra writable root, repeatable, `workspace-write` only; passed as absolute `--add-dir` values in order |
| `--worktree` | `run` only, `workspace-write` in Git only: Codex's own managed worktree; no workspace lock |
| `--timeout <duration>` | `600s`, `30m`, `1h` or bare seconds, at most the platform timer maximum; the run is stopped with its process group and reports exit `124` |
| `--save-log <path>` | Also write the raw, unredacted event stream to `<path>`, mode `0600`; a symbolic link or other non-regular file there is `ARGUMENT_INVALID` |
| `--prompt <text>` | Prompt; default standard input, read as UTF-8 |

The Codex command line is `codex exec --cd <dir> --sandbox <s> --model <slug> -c model_reasoning_effort="<e>"
[--skip-git-repo-check] [--worktree] [--add-dir <dir>]... --json -`, with `resume --json <session-id> -` in place of
`--json -` for a resume; `--skip-git-repo-check` is added outside Git.

## Output

```text
[CODEX_RUN: 019a-session exit_code=0 sandbox=workspace-write model=gpt-6-luna effort=high workspace=/src/app fingerprint=sha256:1a2b3c4d5e6f7a8b error_events=0 timed_out=false]
[CODEX_ERROR_EVENT: {"type":"error","message":"..."}]
[CODEX_STDERR: ...]
[CODEX_FINAL_MESSAGE: - lines=3]
<final agent message>
[CODEX_STATUS: 4242 session_id=019a-session sandbox=workspace-write model=gpt-6-luna effort=high workspace=/src/app started_at=2026-12-11T10:00:00Z updated_at=2026-12-11T10:02:13Z events=item.completed:4,thread.started:1 last_event=item.completed last_item=command_execution last_item_outcome="exit 0"]
[OK: no live Codex runs]
[CODEX_FINGERPRINT: sha256:1a2b3c4d5e6f7a8b workspace=/src/app]
```

`CODEX_STDERR` lines (the last 30 Codex wrote) appear only when the run failed. A run that started and failed prints
its result first, then its advisory. `--format json` prints one object:

| Command | Fields |
| --- | --- |
| `run`, `resume` | `session_id`, `exit_code`, `sandbox`, `model` (the concrete slug), `effort`, `workspace`, `workspace_fingerprint` (`null` when the end-of-run read failed), `timed_out`, `saved_log`, `error_events`, `stderr` (empty on success), `final_message`, `errors` |
| `status` | `runs`: a list of `pid`, `workspace`, `sandbox`, `model`, `effort`, `session_id`, `started_at`, `updated_at` (UTC, seconds), `event_counts`, `last_event`, `last_item`, `last_item_outcome` |
| `fingerprint` | `workspace`, `fingerprint` |

Event counts use the Codex event types `thread.started`, `turn.started`, `turn.completed`, `turn.failed`,
`item.started`, `item.updated`, `item.completed` and `error`, and `other` for any other. An item outcome is
`exit <n>`, `<n> changes` or the item status, never its text. Error events are the top-level `error` and
`turn.failed` lines, each cut to 2000 characters, the last 20 kept; an item that completed as `failed` (a command that
exited non-zero) is part of the work and never fails the run. A line that is not a JSON object fails the run; an
event of an unknown type is counted and ignored. `status` lists runs oldest first (start time, then process ID).
The final message after `[CODEX_FINAL_MESSAGE: - lines=<n>]` is free text of exactly `<n>` lines
(`ARCH-08-1-agent-output`).

## Errors

| Code | Exit | When | Fix |
| --- | --- | --- | --- |
| `ARGUMENT_INVALID` | 2 | sandbox bypass, `--add-dir` with `read-only` or empty, effort grammar or level, empty prompt, `--timeout`, `--cd`, session ID or model token | the named option |
| `CODEX_NOT_INSTALLED` | 2 | the Codex executable cannot be found or started | install the Codex CLI or set `DEVKIT_CODEX_BIN` |
| `CODEX_MODEL_INVALID` | 2 | unreadable or malformed models cache, alias without a cache, alias with no listed model of its family, slug the cache does not list | a listed slug |
| `CODEX_WRITER_ACTIVE` | 2 | a live run holds the writer lock of the workspace or session | wait until that process ends |
| `CODEX_STATE_INVALID` | 2 | the state directory cannot be created, is not owned by the user or cannot be made private, or its file system refuses locks | `DEVKIT_CODEX_STATE_DIR` |
| `CODEX_GIT_FAILED` | 2 | a Git read the fingerprint needs failed (no digest), or the check whether `--cd` of `run` or `resume` is in a Git work tree failed other than by reporting no repository (no session starts) | the Git error in `[DETAIL]` |
| `CODEX_TIMEOUT` | 1 | the run exceeded `--timeout` | inspect partial changes before resuming |
| `CODEX_QUOTA` | 1 | an error event or standard error carries Codex's quota or rate-limit wording (`quota exceeded`, `rate limit exceeded`, `usage limit`, `too many requests`) | retry after the limit resets |
| `CODEX_AUTH` | 1 | an error event or standard error carries Codex's authentication wording (`401 Unauthorized`, `not logged in`, `login required`, `authentication failed`) | `codex login` |
| `CODEX_FAILED` | 1 | non-zero exit, error event or invalid event line | inspect partial changes before resuming |

The classification order is timeout, quota, authentication, invalid line, other failure. The quota and
authentication match is a text heuristic over Codex's wording; a bare status number is not matched. A run whose end-of-run
fingerprint read fails reports `CODEX_GIT_FAILED` (exit 2 after the result) with its session ID and final message in
`[DETAIL]`, unless the run itself failed. No `fix` names a devkit command.

## Environment and state

| Variable | Default |
| --- | --- |
| `DEVKIT_CODEX_BIN` | `codex` on `PATH` |
| `DEVKIT_CODEX_MODELS_CACHE` | `~/.codex/models_cache.json`: an object whose `models` list holds `slug`, `visibility`, `priority` and `supported_reasoning_levels` |
| `DEVKIT_CODEX_STATE_DIR` | `<tempdir>/devkit-codex-<uid>` |

The state directory is created `0700` and must be a directory the user owns; one open to others is made private.
Every file in it is created `0600`:

| File | Content |
| --- | --- |
| `workspace-<digest>.lock` | Writer lock of a resolved workspace path; `<digest>` is the first 32 hex digits of its SHA-256 |
| `session-<digest>.lock` | Writer lock of a resumed session ID |
| `run-<id>.lock`, `run-<id>.json` | One live run: its lock and its status entry, replaced atomically on each event other than `item.updated` |

A writer lock is an exclusive, close-on-exec `fcntl.flock` the devkit process holds for the run's whole life, so the
kernel releases it when that process ends and no process Codex starts keeps it; the file records the holder's process
ID and is never removed. `SIGTERM` or `SIGHUP` to `run` or `resume` stops the Codex process group first and exits
`128 + <signal>`; `SIGKILL`, which no process can catch, releases the lock while Codex may still run. A status entry whose lock no process holds is
stale: `status` skips and removes it.

## Fingerprint

`sha256:` and the first 16 hex digits of a SHA-256 over, in order: the HEAD commit (empty when unborn), `git status
--porcelain=v1 -uall --no-renames`, `git diff --cached --binary`, `git diff-files -p --binary`, and the path and
content (or link target) of every untracked, not ignored file. Every Git read runs with `--no-optional-locks` and
`core.fsmonitor=false`, without textconv or external diff drivers, and with inherited repository-locating `GIT_*`
variables dropped, so no object or `index.lock` is written. Outside a Git work tree the fingerprint is `not-git`.
