# Dispatch commands

## Agent dispatch alpha

`CAP-DLV-agent-dispatch` defines independent foreground turns through an installed ACP adapter.
`devkit codex` has its own options and state below.

### Usage

Run these examples from an environment with the extension installed. Choose a supported model ID
for your login before requesting a model.

```bash
uv run devkit dispatch run --target pi --prompt "Identify the main action" --image screen.png --format json
uv run devkit dispatch run --target codex --prompt "List the missing states"
uv run devkit dispatch run --target antigravity --prompt "Describe this layout" --image screen.png
uv run devkit dispatch compare --target @visual --target codex --prompt "Review the contrast" --image screen.png
uv run devkit dispatch compare --preset design-review --prompt "Review the contrast" --image screen.png --format json
uv run devkit dispatch parallel --file jobs.json --jobs 2 --timeout 90 --format json
uv run devkit dispatch status
uv run devkit dispatch status --recent --format json
uv run devkit dispatch status RUN --format json
uv run devkit dispatch stop ATTEMPT
uv run devkit dispatch resume SESSION --prompt "Explain your first finding" --image screen.png --format json
```

Replace RUN, ATTEMPT and SESSION with the local IDs from the result or status.
Request a stop in a second terminal. Check the run again to see the outcome.
A stopped local process can leave upstream work unresolved. Inspect saved partial output before starting
any independent replacement. No automatic retries occur.

Each parallel job requires nonblank strings `target` and `prompt`. The only optional fields are
`model` (nonblank string), `images` (ordered list of paths) and `expect` (`image` or `file`).
An unknown field, different repeated `--model` values or a model conflicting with a profile
refuses the whole command with `DISPATCH_INPUT` and exit 2 before any peer starts.

Example `jobs.json` for two different prompts

```json
[
  {"target":"@visual","prompt":"Find clipping","images":["screen.png"]},
  {"target":"codex","prompt":"Suggest three labels"}
]
```

| Flag | Value | Effect |
| --- | --- | --- |
| `--target` | Agent name or `@profile` | Select one agent on run or repeat on compare. Repetitions are separate assignments. |
| `--model` | Model ID | Request one model on run. Use `model` on a parallel job. |
| `--preset` | Preset name | Expand ordered selectors on compare. Omit direct targets. |
| `--prompt` | Nonblank text | Required for run, compare and resume. |
| `--image` | Local PNG | Repeat on any prompt command. Parallel accepts `images` in each job. |
| `--expect` | `image` or `file` | Require verified output of this kind. Parallel accepts `expect` in each job. |
| `--jobs` | 1–8, default 3 | Bound concurrent attempts on compare or parallel. A batch contains 1–32 assignments. |
| `--timeout` | 1–3600 seconds, default 300 | Per active attempt on submissions. Cancellation and shutdown can add up to five seconds. |
| `--format` | `text` or `json` | Choose stable text facts or one JSON object. |

### Configuration

In `~/.config/devkit/dispatch.toml`, replace the paths with trusted absolute directories and the example
model with one the adapter accepts. Use only installed executables you trust with the account.
The [extension README](../../../../extensions/devkit-dispatch/README.md) lists prerequisites.

```toml
bin_dirs = ["/Users/example/.local/dispatch/bin", "/opt/homebrew/bin"]

[profiles.visual]
agent = "pi"
model = "provider/model-id"

[presets.design-review]
agents = ["codex", "antigravity", "@visual"]
```

Profiles select one of `pi`, `codex`, `antigravity` or `claude` with an optional model.
Presets accept agents or profiles in order. Nested presets and project launcher settings are unsupported.
A compare sends one capture of the prompt and images to every assignment. Different agents can add
their own system instructions and use their own tools. Answers are independent and unranked.

Jobs JSON and the set of captured input images each have a separate 32 MiB limit.
A single bridge output line over 16 MiB fails transport.

### Evidence and recovery

A PNG input or artifact can contain at most 8 MiB. PNG validation bounds inflated scanlines to
64 MiB and checks chunk ordering, checksums, compressed data and row lengths. An opaque file must
contain at least one byte. The collector budgets 32 MiB per attempt. Send a PNG as an ACP image block
with `mimeType: image/png` and base64 `data`. A completed tool update can carry that block inside
`content[].content` or report `rawOutput` fields. A tool can save a fresh regular file directly in
`DISPATCH_OUTPUT_DIR` and report its filename or absolute child path. Do not supply links or nested paths.
A path in prose provides no evidence.

```json
{"sessionUpdate":"tool_call_update","toolCallId":"render","status":"completed","rawOutput":{"savedPath":"result.png"}}
```

Use `path` or `savedPath` for a saved file and `data` for inline bytes. Mark an image with
`kind: image`, `mimeType: image/png` or a `.png` filename. `base64` carries inline PNG data.
An image result can also use `result` with explicit image metadata or a PNG base64 prefix.
Check the returned copy against its SHA-256 before using it.

JSON submissions and run inspection return `run_id`, `results`, `errors` and `notices`.
Each result carries zero-based `index`, `target`, requested `model`, `attempt_id`, `session_id`,
`state`, `code`, original `text`, `partial`, `cancellation`, private record `path` and `artifacts`.
An artifact has `kind` plus `path`, `size` and `sha256` or a rejection `reason`. Text uses
`DISPATCH_RUN`, `DISPATCH_ATTEMPT`, `DISPATCH_ARTIFACT` and `DISPATCH_STOP` facts.
A plain status lists active identities. `--recent` lists the last 20 runs by creation time.
Stop reports `requested`, `terminal` or `interrupted`. For record layout see `DESIGN-dispatch-state`.

Exit 0 means successful submission results or successful inspection or stop handling.
Exit 1 preserves every result alongside the failed attempts' advisories. A refusal exits 2 and
uses the standard JSON `error` envelope. The CLI keeps saved failure codes as data during inspection.

For `DISPATCH_SESSION`, a changed local binding refuses resume with exit 2 and `error.code`.
An upstream attachment failure is a collected outcome with exit 1 and `results[0].code`.
Neither case submits the new prompt. A missing launcher is a collected `DISPATCH_SETUP`
outcome for its assignment. If the private state cannot be opened, the same code appears
in `error.code` with exit 2.

| Artifact reason | Trigger |
| --- | --- |
| `invalid_report` | Unsupported block or kind, or missing or conflicting data and path fields. |
| `invalid_base64` | Invalid or noncanonical base64. |
| `invalid_png` | Invalid PNG structure, checksums, scanlines or palette indexes. |
| `oversize` | The candidate exceeds 8 MiB or the remaining 32 MiB attempt budget, or PNG scanlines exceed 64 MiB. |
| `unsafe_path` | A path fails the direct-child filename check. |
| `unsafe_directory` | A pinned output or evidence directory was replaced or has group or other permissions. |
| `unsafe_file` | A nonregular file or a file with a link count other than one. |
| `changed_file` | Identity, timestamps, size or read length changed during capture. |
| `empty` | No bytes were recovered from the candidate. |
| `copy_failed` | The stored copy failed the size or digest check. |
| `unavailable` | A file is missing or another read or write operation failed. |

### Codes

| Code | Level | Condition | Fix |
| --- | --- | --- | --- |
| `DISPATCH_RUNNING` | info | Work is queued or running | Inspect the run again. |
| `DISPATCH_OK` | info | Validated turn completed | Read the answer and evidence. |
| `DISPATCH_INPUT` | error | Invalid request, configuration or local input | Check selectors, paths, options and the job schema. |
| `DISPATCH_SETUP` | error | Local setup or launch failed | Check trusted paths, versions, symlinks and write permissions. |
| `DISPATCH_MODEL` | error | Adapter rejected model selection | Choose a supported model on a fresh run. |
| `DISPATCH_SESSION` | error | Binding changed or attachment failed | Restore the original launcher and working directory or start an independent turn. |
| `DISPATCH_BUSY` | error | Writer active or previous submission unresolved | Check the owner and inspect saved evidence. Avoid duplicate submissions. |
| `DISPATCH_UNKNOWN` | error | Unknown local identity | Check IDs with status. |
| `DISPATCH_TRANSPORT` | error | Bridge, peer or turn failed | Check adapter access and inspect partial output. |
| `DISPATCH_TIMEOUT` | error | Attempt exceeded its deadline | Inspect partial evidence and confirm upstream state. |
| `DISPATCH_STOPPED` | error | Stop or cancellation ended the attempt | Check the cancellation field before further work. |
| `DISPATCH_INTERRUPTED` | error | Owner interrupted or gone | Inspect the saved run and check upstream state separately. |
| `DISPATCH_EMPTY` | error | No matching answer or valid artifact | Check agent output support. |
| `DISPATCH_ARTIFACT` | error | Reported bytes or path rejected | Inspect the reason and check limits and file location. |
| `DISPATCH_MISSING` | error | Required kind absent | Verify the peer can supply that artifact. |

## Headless Codex

`devkit codex` runs, resumes, lists and fingerprints headless Codex CLI sessions. It ships in the `devkit-dispatch`
wheel and is meant for use outside a project, from the user's global devkit tool. Semantics: `CAP-DLV-codex-dispatch`;
invocation form: `ADR-global-tool-dispatch-invocation`.

### Usage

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

### Output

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

### Errors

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

### Environment and state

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

### Fingerprint

`sha256:` and the first 16 hex digits of a SHA-256 over, in order: the HEAD commit (empty when unborn), `git status
--porcelain=v1 -uall --no-renames`, `git diff --cached --binary`, `git diff-files -p --binary`, and the path and
content (or link target) of every untracked, not ignored file. Every Git read runs with `--no-optional-locks` and
`core.fsmonitor=false`, without textconv or external diff drivers, and with inherited repository-locating `GIT_*`
variables dropped, so no object or `index.lock` is written. Outside a Git work tree the fingerprint is `not-git`.
