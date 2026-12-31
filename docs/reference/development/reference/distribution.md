# devkit_dist.features.distribution

Distribution commands of the `devkit` CLI: packaging, projecting and synchronizing AI agent assets. They ship in
the `devkit-dist` wheel with project support, `devkit_dist.features.search`, `devkit_dist.features.host` and the root command line; the harness
commands of `devkit-agt` mount under the same executable. The normative specifications are listed in
[section 5](#5-specifications).

---

## 1. Quick Start

```bash
# Read each URL from the chosen release-inventory.json or copy its generated release-note command.
uv add --dev "devkit-dist @ <devkit-dist-inventory-wheel-url>" \
  "devkit-core @ <devkit-core-inventory-wheel-url>" \
  "devkit-cli @ <devkit-cli-inventory-wheel-url>" \
  "devkit-advisory @ <devkit-advisory-inventory-wheel-url>" \
  "devkit-starter @ <devkit-starter-inventory-wheel-url>"                     # the CLI and a content package
uv run devkit add starter                              # devkit and advisory are deployed by default; select the rest
uv run devkit sync --agent codex --agent claude-code   # projections go to every supported agent unless narrowed
uv run devkit status --bundles
```

`devkit-agt` (the harness) pins the selected actual version of `devkit-dist`; a Git installation declares one of them, never
both, and a release-wheel installation of `devkit-agt` names the `devkit-dist`, `devkit-core`, `devkit-cli` and `devkit-advisory`
wheels next to it only because no index serves them.
In this monorepo, run `uv sync --all-packages` first, then `uv run --package devkit-dist devkit sync -w <target-directory>`.

Every distribution command takes `-w/--workspace-root <dir>`. Without it, the devkit root is the Git top level
of the current directory; outside a Git work tree it is the nearest directory (the current one first, then its
parents, never the home directory or above it) that contains `.devkit/`, else the current directory. A `-w` that is
not an existing directory, or one below the top level of a Git work tree, is `ARGUMENT_INVALID`: inside a
repository `.devkit/` lives at the top level only. A `.devkit/` below the top level of a work tree whose top level
has none is `DEVKIT_ROOT_NESTED` ([core reference](core.md)).
`sync`, `add` and `remove` print text by default (see [Sync output and notices](#sync-output-and-notices)) and
take `--format json`. Every other command prints exactly one JSON object on stdout: the result (`override list`
wraps its entries as `{"overrides": [...]}`), or `{"error": {...}}` when the command fails. A JSON result carries
its errors, warnings and notices, so nothing is rendered on stderr in JSON mode; in text mode they are Agent
Advisory Protocol blocks on stderr. Exit code `0` is success; `1` is returned by `devkit sync --check` when a synchronization is needed,
by `devkit sync --locked` when it would change committed files, by `devkit status` when its report shows a problem,
and for `CONFIG_LOCAL_CHANGED` or `CONFIG_LOCAL_RENDER_STALE`. Other failures use their advisory exit status,
usually `2`, including an invalid argument such as a
malformed `bundle[:preset]` or `--agent` combined with `--no-agents` (see
`ARCH-08-cross-cutting`).

---

## 2. CLI Commands

Lifecycle `hook` assets use these same bundle and sync commands. Bundle plans include `host_hooks`; `devkit status`
reports each recorded hook under `host_hooks` (validity and last observation, without loading handlers) and its
problems under `errors`.
Shared-file ownership, codes and setup: [Host Integration Reference](host.md).

| Command | Description |
| --- | --- |
| `devkit sync [options]` | Synchronizes the selection: managed copies under `.devkit/managed/`, native projections, seeded files that do not exist yet and the root `AGENTS.md` guidance block, in one transaction (`CAP-DIST-sync-and-transactions`). |
| `devkit add <bundle>[:<preset>]...` | Joins bundles or presets to the selection in `.devkit/config.toml` (default preset when none is named), then synchronizes. |
| `devkit remove <bundle>...` | Deselects bundles in `.devkit/config.toml` (`false` for an auto-selected bundle), then synchronizes; a removed bundle's override directory stays and is named in `OVERRIDE_RETAINED`. |
| `devkit status` | Read-only report of the installed state against the receipt; see [below](#devkit-status). |
| `devkit status --bundles` | Prints the bundle listing instead of the status report: `installed` (content packages, bundle metadata, available and default presets, selection state `builtin`, `auto_select`, `opted_out`), `synchronized_assets`, `seeded`, `overrides` and `notices`. Unlike the status report, it does not check the recorded paths on disk, so a symlinked managed file never fails it (`devkit status` reports it). Exits `0`, or `1` under `--strict` for a warning under `notices`. |
| `devkit config show` | Read-only effective checkout preferences (shared `.devkit/config.toml` with the ignored `.devkit/config.local.toml` over it, then defaults): `configuration`, `sources` (the workspace-relative file, or `default`, behind each dotted key), `presentation_language` and `notices` (`PRESENTATION_LANGUAGE_UNSUPPORTED`, `CONFIG_TABLE_DEPRECATED`). |
| `devkit config task-approach` | Resolve or inspect one task alongside the current project default. See [Task approach](#task-approach). |
| `devkit config template` | Writes the commented template into `.devkit/config.toml`: devkit's top-level keys, the tables installed engines register for the reserved names (`devkit.config_tables`: `gates`, `workflow` and `worktree` with `devkit-agt`), and the `[tool.<name>]` tables of the installed tools, at defaults or with marked examples when unset, only the parts the file lacks, keeping the bytes and line endings of existing lines (`CAP-DIST-sync-and-transactions`). Prints `path`, `state` (`created`, `updated`, or `unchanged` exactly when the file's bytes stay the same), `added` (every key and table name written, commented ones included) and `notices`; an invalid file is `CONFIG_INVALID` and is left alone. `--print` writes nothing and adds `text`, the whole file a write would produce. |
| `devkit context <operation>` | [Assignment notes](#assignment-notes) for recovery and verified updates. |
| `devkit get-context <bundle>` | The bundle constitution, the header catalog of its instructions and the `documents` list of its declared context directory merged with the directories the installed `devkit.context_documents` providers list for the working directory (`--for <dir>`, else the cwd inside the project, else the root; a bad `--for` is `ARGUMENT_INVALID`); `documents_elsewhere` names the directories they only mention (`path`, `files`), and `notices` carries one `CONTEXT_DOCUMENTS_EXTENSION_FAILED` per failed provider (exit `1` under `--strict`). JSON-only (`CAP-DIST-context-and-playbooks`). |
| `devkit playbook get <bundle>/<playbook>` | Exact receipt-backed retrieval by asset ID or declared alias (an exact ID wins; `alias` names the alias used; an alias several effective headers declare is `PLAYBOOK_ALIAS_AMBIGUOUS`): complete body, effective metadata, source path/hash and context requirements. JSON-only, no execution or discovery (`CAP-DIST-context-and-playbooks`). |
| `devkit playbook search <query>` | Search over synchronized playbook `name` and `description` (aliases are identifiers, never ranked): hybrid with the `search` extra (`devkit-dist[search]` or `devkit-agt[search]`), else lexical BM25; `--mode`, `--min-score`, `--min-similarity`, `--limit`, `--max-bytes` (`CAP-DIST-context-and-playbooks`). |
| `devkit override list` | Tracked project overrides: `bundle`, `asset`, `kind`, `relative_path`, `drift_detected` and `orphaned` (`true` for each override the `OVERRIDE_ORPHANED` warning names). The digests that decide the flags stay in the receipt. |
| `devkit override create <bundle>:<asset> [--force]` | Copies every upstream file of a selected, non-seeded asset to `.devkit/overrides/` (plus a baseline copy), records the current upstream as its baseline and synchronizes; `--force` overwrites existing override files and the baseline. |
| `devkit override diff <bundle>:<asset>` | Per file: what upstream changed since the baseline, and what the override changed; with `drift_detected`, no digests. |
| `devkit override accept <bundle>:<asset>` | Records the current upstream as the override's baseline after review, then synchronizes (as `create` does), returning the sync's notices; under `override_drift = "block"` with other overrides still drifting it only records the baseline (`OVERRIDE_SYNC_DEFERRED`). |
| `devkit override remove <bundle>:<asset>` | Deletes the override files of the asset's upstream files and its baseline, then synchronizes the pristine upstream files; any other project file under the override stays (`ORPHAN_LEFT`). |
| `devkit bundle validate <source>` | Verifies `bundle.toml`, the declared sources, the kind-specific headers (instructions, playbooks, workflows, role contracts) and every per-agent rule a sync applies (`CAP-DIST-manifest-spec`). `<source>` is the bundle directory. Prints `name`, `version` and `assets` (the number of declared assets). |
| `devkit bundle plan <source> [--preset <name>] [--agent <name>]...` | Previews every destination a local bundle deploys (managed copies, native projections, generated entry skills, seeded files), computed by the same inventory as `sync`, without a consumer project. Defaults: the default preset (else `all`) and every supported agent. Prints `bundle`, `version`, `preset`, `agents`, `assets` (as in the sync result), `files` (`destination`, `sha256`, `mode` as an octal string such as `"0644"`) and `seeded` (`destination`, `asset`, `sha256`). An unknown `--preset` is `SELECTION_INVALID` targeting `--preset`, with the plan command without `--preset` as its fix and one `[DETAIL]` plan command per declared preset. |

Override semantics are specified in `CAP-DIST-workspace-ownership`.

The `devkit-development` wheel mounts both commands. Run `uv run devkit add development` for both
asset sets and `uv run devkit remove development` to withdraw them. The latter leaves installed command
providers in place. See the [paired upgrade procedure](../../../../guides/install/paired-development.md).

### Task approach

Send one UTF-8 JSON object on stdin to `devkit config task-approach [--workspace-root ROOT] [--format json]`.
The Python equivalent is `ResolveTaskApproach().execute(root, request)` from `devkit_dist.features.project`.
It takes a workspace path and JSON bytes, text or a mapping. It returns a `TaskApproachResult` containing
`project` (`DevelopmentApproach`) and `task` (`TaskApproach`). The CLI prints these fields in one object
and exits 0. It collects no notices. See `CAP-DIST-sync-and-transactions#task-inspection`.

| Field | Values |
| --- | --- |
| `mode` | Required string, `new` or `continue`. |
| `task_id` | Host-assigned, globally unique nonsecret string of 1–128 ASCII letters, digits, dots, underscores or hyphens. Required on intake. Missing on continuation leaves the request unresolved. |
| `entry` | Optional on intake. Use `/spec` for `sdd` or `/adaptive-dev` for `adaptive-dev`. Either selector on continuation makes it unresolved. |
| `state` | Continuation only. Use `active`, `finished` or `unknown`. Only `active` permits continuation. |
| `evidence` | Continuation only. Supply every attributable task object in an array. At least one is needed. Identical copies agree. |

Each task has exactly `task_id`, `approach` (`sdd` or `adaptive-dev`) and `origin`.
An inherited origin is `default` (SDD only) or `.devkit/config.toml` (either).
An explicit origin is the matching selector, including when the values coincide.
Requests reject duplicate keys, unknown fields, unknown values and wrong types before assessing continuity.

Use one intake authority per request. Keep the first successful task object before dispatch.
Retry intake only if no result was retained or used. Pass the task unchanged to delegates and in resume instructions.
Check the project, request and active status independently against the current session, handoff or work record.
Completion retires the ID. The resolver stores nothing and cannot verify caller assertions or omitted evidence.

For work predating selection, identify the live request and assign an ID once if needed.
Use `legacy-record` for an approach established by matching records. When consistent records are insufficient,
use `legacy-confirmed` with user confirmation of the historical approach. Resolve conflicting attribution first.
Missing records establish neither approach. Recover a lost contemporary reference with its original origin.

With no shared setting, send the following input.

```json
{"mode":"new","task_id":"a7","entry":"/adaptive-dev"}
```

The result keeps the project default separate.

```json
{"project":{"approach":"sdd","source":"default"},"task":{"task_id":"a7","approach":"adaptive-dev","origin":"/adaptive-dev"}}
```

Sending that task for `b8` fails with `TASK_APPROACH_UNRESOLVED`.

```json
{"mode":"continue","task_id":"b8","state":"active","evidence":[{"task_id":"a7","approach":"adaptive-dev","origin":"/adaptive-dev"}]}
```

If the live handoff independently identifies `a7`, retry with its ID. Its task stays the same across valid policy changes.

```json
{"mode":"continue","task_id":"a7","state":"active","evidence":[{"task_id":"a7","approach":"adaptive-dev","origin":"/adaptive-dev"}]}
```

### Assignment notes

`CAP-DIST-working-context` covers optional notes. Run `uv run devkit context <operation>` in the bound
checkout or select it with `-w, --workspace-root`. Use `--format text` (default) for a `CONTEXT` line
and any `EVIDENCE` lines, or `--format json` for one object. Success exits 0.
After loading development guidance, run `uv run devkit context refresh` before reconstructing the task.
No stdin, name, receipt or task ID is needed. A distinct Codex thread with a native binding in the checkout
gets a verification reminder and its latest saved check. With several notes it gets `contexts` grouped
by original task, one row per assignment. Check pending decisions, corrections and outstanding work.

- Use `uv run devkit context refresh --tag research` for a filtered overview.
- Use `uv run devkit context refresh search` for one detail. For equal names across tasks append
  `--task-id build-7` using the overview. Add `--evidence` only for a single detail.
- A detail includes the confirmed view plus `task_id`, `approach`, `origin`, `request`, `tags` and
  `reminder`. Neither a filter nor a detail selects a target for writes.
- Older version 1 notes remain confirmed-only until the Host verifies and replaces them.
  Use `refresh --confirm` separately. A failed confirmation never falls back to a native read.

Recover original evidence independently from the conversation, a handoff or an active record.
A delegate asks the Host to confirm or reissue the current brief. Reload approach and role guidance.
If the original evidence is missing, request confirmation and hold the work. A reminder, branch or receipt
alone cannot establish task continuity. With no distinct thread, use the verified brief alone.

| Source | What to recover for `refresh --confirm` |
| --- | --- |
| Git and shell | Obtain `project` with `git rev-parse --path-format=absolute --git-common-dir`, `worktree` with `git rev-parse --show-toplevel` and `caller` from `CODEX_THREAD_ID`. Supply all three. The command checks them against the environment. |
| Independent handoff or verified active record | Reconstruct `task_context` with the original ID, approach and origin and all attributable evidence. Verify the request reference, assignment key, role and exact scope. Only then set `confirmed: true`. |
| Successful read | Recover the display name, brief, completion condition, saved progress and current version. No cached generation or revision is needed. |

Before resuming, compare the result with current instructions, ownership, files and any unresolved effects.
Read success grants no permission to write or retry. A reader cannot checkpoint. An authorized writer
or Host can use the returned version to checkpoint within its existing scope.

Each operation other than native refresh takes one UTF-8 JSON object on stdin with unique keys and no extra fields.
Text fields require nonblank strings. Exclude secrets, personal data and transcripts.

- Include `task_context` (the [active continuation](#task-approach) object), `project` (canonical absolute
  common Git directory), `worktree` (canonical absolute checkout root), `request` (stable request reference)
  and `assignment` (stable key).
- For Host operations add `host` (observed Host thread) and `authorized: true`.
  Bind early after verifying the shell ID. For a delegate, compare its distinct ID from spawn
  (when it identifies the shell) or early handoff with the Host and siblings. Use role `host`
  and key `host` for the main assignment. Additional Host assignments need separate keys
  and unique Host names within the task. A child has one `reader` or `writer` assignment per checkout.
- For confirmed reads and checkpoints add `caller` (observed thread), `role`, exact `scope`
  and `confirmed: true`. A thread match or old receipt alone proves no assignment.

| Operation | Additional input | Result |
| --- | --- | --- |
| `bind` | Host fields plus `caller`, `role`, `scope`, `name`, `completion`, `brief` and optional `tags` (array of distinct nonblank strings). | Nonsecret receipt with `assignment`, UUID `generation` and integer `revision` starting at 0. |
| `bind` to report a collision | Five common fields and Host fields plus `caller`, `generation`, `revision` and `shared: true`. | `{"shared": true}` without a new assignment. |
| `refresh --confirm [--evidence]` | Confirmed read fields. No name or receipt needed. | Receipt, name, role, scope, completion, brief and saved fields. Only `--evidence` includes saved links. |
| `checkpoint` | Confirmed read fields plus observed `generation`, `revision` and nonempty `changes` object. | Generation and incremented revision. |
| `correct --preview` | Host fields and the child's exact `caller`, `role` and `scope` from the live binding. | Generation and revision only. |
| `correct` | Correction preview input plus observed pair and `correction` below. | Same generation and incremented revision only. |
| `bind --replace --preview` or `retire --preview` | Host fields plus independently verified `previous_caller` and `stopped: true`. | Generation and revision only. |
| `bind --replace` | Preview input plus observed pair and replacement bind fields. | Fresh receipt. Only unchanged role and scope retain progress. |
| `retire` | Preview input plus observed pair after preserving handoff facts. | `{"retired": true}`. |

Host and writer checkpoints accept `progress`, `pending`, `next_action` and `evidence` (array of links).
Include `instruction`, `rationale` and `next_action` together for a correction. Only the Host may add
`outstanding`. Readers cannot checkpoint. Recheck ownership and the previous caller's stop before replacement or retirement.

#### Correct one live assignment

Notify the affected delegate separately. In its checkout the binding Host can use
`uv run devkit context correct --preview --format json` without stopping the child or having a Host note.
Use the five common fields and Host fields above plus the child identity from the verified bind handoff.
For `uv run devkit context correct --format json`, add the returned `generation` and `revision` and a
`correction` object with these four fields. Include every still-applicable constraint.

```json
{"instruction":"Review empty input only","rationale":"The user paused edits","completion":"Report one finding","next_action":"Inspect the empty input test"}
```

After a competing save, review the live assignment and repeat preview before deciding whether to retry.
Bare, confirmed and filtered reads show `direction_source=host` and the current brief, instruction,
rationale, completion and next action. Detail adds `progress_status=unverified`. A fresh checkpoint
can supply progress but cannot change that direction. Verify the latest brief before acting.
Delivery and cancellation need their own checks. Hold uncertain work and recheck late results.

For `bind --replace` with unchanged role and scope, reuse the corrected brief and completion.
To supersede a correction, verify the change and include a complete `correction` matching both bind
fields. Omit it on an uncorrected assignment or a change of role or scope. Changed access drops private
progress and correction. Send only permitted current instructions in the new brief.

#### Shared callers and retirement

If two actors report the same ID in a checkout, withhold child access before any lookup.
For an existing binding, have its authorized Host report the collision using the current pair.
If the version is lost, verify cessation and preview first. The hold blocks native and confirmed
reads for the ID in that checkout until withdrawal of the last affected binding there.
If reporting fails, stop using that route. Use briefs until verified replacement onto distinct threads.
The command cannot detect silent reuse of an identical environment.

To close search, verify that its activity has stopped. Check each delegate's independent stop and report.
Transfer applicable findings with source assignment and version, scope, rationale, open checks and
evidence to an authorized parent checkpoint or handoff. Reread the destination. Retire stopped children
one at a time, then search by exact assignment and version. The Host can continue navigation.
For a Host's own note, `stopped: true` refers to that assignment. A delegate cannot attest to its own stop.
After interruption compare retained sources with remaining bindings. After a stale preview recheck the
new facts before repeating it.

Run this simulation from the project root. It uses a disposable Git repository and synthetic caller
to demonstrate both reads after one binding.

```sh
uv run python - <<'PYTHON'
import json, os, pathlib, subprocess, sys, tempfile

with tempfile.TemporaryDirectory() as directory:
    root = pathlib.Path(directory).resolve()
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    task = {"task_id": "demo", "approach": "sdd", "origin": "default"}
    common = dict(task_context=dict(mode="continue", state="active", task_id="demo", evidence=[task]),
                  project=str(root / ".git"), worktree=str(root), request="demo-request",
                  assignment="host", caller="example", role="host", scope="README.md")

    def run(*args, **fields):
        return json.loads(subprocess.check_output(
            [sys.executable, "-m", "devkit_dist", "context", *args, "--format", "json"],
            cwd=root, env=dict(os.environ, CODEX_THREAD_ID="example"),
            input=json.dumps({**common, **fields}).encode()))

    receipt = run("bind", host="example", authorized=True, name="Review",
                  completion="Report findings", brief="Inspect the README")
    run("checkpoint", **receipt, confirmed=True,
        changes=dict(instruction="Leave the index alone", rationale="Separate staging",
                     next_action="Inspect the unstaged diff"))
    first = subprocess.check_output(
        [sys.executable, "-m", "devkit_dist", "context", "refresh"],
        cwd=root, env=dict(os.environ, CODEX_THREAD_ID="example"), stdin=subprocess.DEVNULL)
    assert b"Inspect the unstaged diff" in first and b"Verify" in first
    print(run("refresh", "--confirm", confirmed=True)["next_action"])
PYTHON
```

Expect `Inspect the unstaged diff`. See [assignment errors](#assignment-errors) on refusal.

### Sync Options

A missing whole `.codex/hooks.json` can also be restored from unchanged receipt `host_hooks` under `--locked`;
existing shared host files are never edited by locked sync. See `CAP-HOST-lifecycle-observation`.

- `--agent <name>` (repeatable): narrows the projection targets, recorded as `agents` in `.devkit/config.toml`.
- `--no-agents`: records `agents = []`, which unlinks unchanged native projections and keeps managed copies.
- `--preset <bundle>[:<name>]`: selects `<bundle>` with `<name>` (else its default preset), replacing that bundle's
  entry. Repeat a bundle to select a union; `<bundle>:all` selects every asset.
- `--no-save`: applies selection flags to this run only, without saving shared selection.
- `--dry-run`: computes the inventory and returns the planned `actions` without writing files or configuration,
  under the shared (reader) project lock.
- `--format text|json` (also on `add` and `remove`): the `[SYNC]`/`[CHANGE]` lines (default) or the whole
  `SyncResult` object ([Sync output and notices](#sync-output-and-notices)).
- `--check`: read-only, for CI, under the shared (reader) project lock, without the post-sync preview `--dry-run` runs. Exits `1` when the workspace needs a synchronization (a missing or stale guidance
  block, a seeded file not written yet and a missing `.devkit/.gitignore` included), and says so with a
  `NOT_SYNCHRONIZED` error (fix `uv run devkit sync`, exit `1`): in text the last stderr block, after the result;
  in JSON under `errors`, which a `--check` result always carries (empty when nothing is needed). Concurrent configuration
  changes also exit `1` (`CONFIG_LOCAL_CHANGED`); other failures use their advisory exit status, such as `2` for
  a hand-edited managed file (`SYNC_CONFLICT`). Existing seeded files are never compared. An orphan alone does not fail `--check`: it is no
  longer managed, so it appears as an `ORPHAN_LEFT` warning on that run and as a `stray` file afterwards if it sits
  under the managed root.
- `--locked`: for a fresh clone, a new worktree and CI. Restores only the Git-ignored managed copies (and native
  projections a repository ignores) to canonical or validated personal output: it creates missing ones, updates
  and removes ones this clone's last sync left unchanged after a pull moved the receipt, and never writes the
  receipt, the root `AGENTS.md` block, seeded files (a deleted one stays missing) or `.devkit/.gitignore`. When the sync
  would change any of them (the installed bundles no longer match the receipt, or there is no receipt), it writes
  nothing and fails with `RECEIPT_STALE` (`INTERACTION`, exit `1`: a negative result, as for `--check`); each other
  error follows its code-specific exit status as in a plain sync: concurrent configuration changes are
  `CONFIG_LOCAL_CHANGED` (exit `1`), and a missing package is `SELECTION_INVALID` (exit `2`). It runs post-sync extensions only when it committed, and
  permits no selection flag, `--dry-run`, `--check` or `--no-save` (`CAP-DIST-sync-and-transactions`).
- `--recover`: rolls back an interrupted transaction from the journal in `.devkit/transient/` without overwriting
  newer edits, under the exclusive project lock, and does nothing else; run `devkit sync` afterwards. Prints
  `[RECOVER: files=<n>]` (`{"recovered_files": <n>}` with `--format json`), `0` when no journal exists; a file edited
  after the interrupted sync is `RECOVERY_BLOCKED` and nothing is restored. Combined with `--agent`, `--no-agents`,
  `--preset`, `--no-save`, `--dry-run`, `--check` or `--locked` it is `ARGUMENT_INVALID` (exit `2`).

### User-global scope

`--global` on `devkit sync`, `devkit add`, `devkit remove` and `devkit status` manages one installation per home
directory instead of a workspace (`CAP-DIST-global-scope`). Install devkit once as a uv tool with the harness and the
content packages: `uv tool install <devkit-dist requirement> --with <devkit-agt requirement> --with <content package
requirement>`, each a wheel path or a full Git requirement as `ARCH-05-3-command-plugins` and the
[installation guide](../../../../guides/INSTALL_GUIDE.md#user-global-installation) show, never a bare package name. The bundles
available globally are those of the environment running `devkit`.

- State: `~/.config/devkit/config.toml` (`schema`, `agents`, `[presets]`, `[bundles]`, `[subagents]`,
  `[presentation]`; any other table is `CONFIG_INVALID`), `installation.json`, `managed/<bundle>/` and `transient/`
  (lock and journal). `XDG_CONFIG_HOME` is not read.
- Destinations: Claude Code `~/.claude/skills/<id>/` and `~/.claude/agents/<id>.md`; Codex `~/.agents/skills/<id>/`
  and `~/.codex/agents/<id>.toml`; Antigravity `~/.gemini/config/skills/<id>/` and `~/.gemini/config/agents/<id>.md`.
  A projected subagent cites its contract by absolute path under `~/.config/devkit/managed/`.
- Selection: only the bundles the global `config.toml` names; `auto_select` is ignored, and no constitution or
  guidance block is deployed. A selection deploying anything but `global_eligible` skills and subagents (a skill
  with no generated context prerequisite) and unseeded documents is refused with `GLOBAL_ASSET_INELIGIBLE`.
- Flags: `sync --global` takes `--check`, `--recover`, `--dry-run`, `--agent`, `--no-agents`, `--preset` and
  `--no-save`; `--locked`, and `--workspace-root` on any command, is `ARGUMENT_INVALID`. `add --global` and
  `remove --global` take `--dry-run`, edit the global `config.toml` and synchronize the global installation in the
  same transaction; `status --global` takes `--bundles`.
- Output: advisories name `devkit <verb> --global ...` in the bare form, since no project environment runs the global
  installation, and home-relative `target_files` as `~/<path>`; result fields (`files`, `actions`, `[CHANGE]` lines)
  stay relative to the home directory. A corrupt global receipt is `RECEIPT_INVALID` targeting
  `~/.config/devkit/installation.json`, whose fix moves it aside (no version control restores it). HOME must be an
  absolute path (`ARGUMENT_INVALID` otherwise). A refused selection, `--check`, `--dry-run` and `status --global`
  write nothing, not even the lock. An edited global file's `SYNC_CONFLICT` fix restores or deletes the file; there are no global
  overrides. `status --global` prints the [status](#devkit-status) object without `guidance_block`, `seeded`,
  `override_drift`, `host_hooks` and `opted_out`.

---

## 3. Project Configuration (`.devkit/config.toml`)

The Git-tracked selection. Its keys, the selection rules and their resolution order are specified in
`CAP-DIST-sync-and-transactions`.

```toml
schema = 1
agents = ["codex", "claude-code"]

[presets]
starter = "daily"
devkit = false  # opt out of an auto-selected bundle
```

Generate the complete commented configuration with `uv run devkit config template`. Selection defaults,
resolution order, rendering and configuration validation belong to `CAP-DIST-sync-and-transactions` §2.
Engine-specific settings belong to their references linked below.


A selection command that creates the file, and `devkit config template`, write commented managed-scope and update-policy keys,
the tables installed engines register for the reserved top-level names (`devkit.config_tables`, entry point named
after the table: devkit-agt registers `gates`, `workflow` and `worktree`), and the registered `[tool.<name>]` tables of
installed tools (`devkit.config_template`). Values show defaults, or marked examples when unset by default
(`CAP-DIST-sync-and-transactions`). A template extension that fails is left out
with a `CONFIG_TEMPLATE_EXTENSION_FAILED` warning (`ConfigTemplateExtensionFailedNotice`: the group could not be
listed (named `discovery`), or it failed to load, raised (`SystemExit` included), has a name that is not a `[tool.<name>]` name, or for `devkit.config_tables` not a reserved table, or returned no
valid tables; `what_to_report` names the entry point), in the command's `notices`, or in the sync result's when a
selection command created the file.

`devkit sync` passes the reserved tables `[rules]`, `[workflow]`, `[gates]`, `[worktree]` and `[integration]` through
untouched, whether or not `devkit-agt` is installed; see the
[Rules Reference](rules.md#project-configuration), the
[Workflow Reference](workflow.md#configuration) and the
`CAP-GATE-commit-gates`.

A leftover `[maintenance]` or `[shared]` table (of removed features) in `.devkit/config.toml`, or `[shared]` in
`.devkit/config.local.toml`, is accepted, never read and left out of the effective configuration
(`CAP-DIST-sync-and-transactions`):

| Code | Level | Class | When | Fields |
| --- | --- | --- | --- | --- |
| `CONFIG_TABLE_DEPRECATED` | `NOTICE` | `ConfigTableDeprecatedNotice` | a leftover `[maintenance]` or `[shared]` table, ignored; one per table per file, from `devkit config show`, `devkit status` (and `--bundles`) and `devkit sync` | message: the table; `target_files`: the configuration file; `fix`: remove the table |

### Sync output and notices

`sync`, `add` and `remove` print what the synchronization wrote, or would write under `--dry-run` and `--check`,
never the deployed state it kept, which is the same on every run:

```text
[SYNC: create=1 update=1 remove=0 seed=0 dry_run=no]
[CHANGE: create .claude/skills/review/SKILL.md]
[CHANGE: update .devkit/installation.json]
```

One `[CHANGE: <create|update|remove|seed> <path>]` line follows per write (a path with whitespace, quotes, brackets, `=`
or a backslash is a JSON string), `.devkit/config.toml` included when a selection command creates or changes it (also under
`--dry-run`, which renders the edit without writing it), and `[OK: the workspace matches the selection]` when there
is nothing to write. A command named in a `[FIX]` or `[DETAIL]` line is written as the agent runs it, `uv run devkit
...` (`ADR-keep-uv-run-as-the-agent-facing-devkit-invocation`); at global scope it is `devkit <verb> --global ...`
(`ADR-user-global-advisory-invocation`, [User-global scope](#user-global-scope)). The warnings
and notices follow on stderr as `[WARN]` and `[NOTICE]` blocks
(`CAP-ADV-agent-advisory-protocol`); `-q` hides the notices, never the warnings, and
`--strict` exits `1` when there is a warning.

`--format json` prints the whole `SyncResult` object instead: `dry_run`, `selection`, `packages`, `assets`,
`actions`, `drift`, `stray`, `unprojected`, `unselected` and `notices`, with nothing on stderr. `drift`, `stray`,
`unprojected` and `unselected` are facts for programs; `notices` holds what the agent must know about them and
about the rest of the sync, as `AdvisoryError` objects at level `WARNING` or `NOTICE` (serialized as `code`,
`level`, `message`, `exit_code` `0`, `advisory`). The library builds every notice, so an embedding caller receives
the same list. `override create` and `override remove` carry the notices of the sync
they run in their own `notices` list.

| Code | Level | Class | When | Fields |
| --- | --- | --- | --- | --- |
| `ORPHAN_LEFT` | `WARNING` | `OrphanLeftNotice` | a hand-edited managed file is no longer desired, or a hand-edited guidance block under `guidance_block = false`: left in place, dropped from the receipt; or `override remove` left project files under the override that no upstream file of the asset has | `target_files`: the files; `what_to_report`: delete or move them |
| `OVERRIDE_DRIFT` | `WARNING` | `override_drift` (`OverrideDriftError`) | an override hides upstream changes (`override_drift = "warn"`); also in `devkit status` `notices`, the same advisory | one advisory for every drifted override. `target_files`: their workspace-relative override files (`.devkit/overrides/<bundle>/...`); for one override `fix` is its `uv run devkit override diff <bundle>:<asset>` and `[DETAIL]` its `override accept`; for several `fix` is `uv run devkit override list` and `[DETAIL]` each `diff` and `accept` |
| `OVERRIDE_RETAINED` | `NOTICE` | `OverrideRetainedNotice` | `devkit remove` deselected a bundle whose `.devkit/overrides/<bundle>/` directory stays (applied again, with drift, when the bundle is selected again) | `target_files`: the directories; `fix`: `uv run devkit add <bundle>:<preset>...` with the presets the bundles deployed; `[DETAIL]`: delete the directories to drop the overrides |
| `OVERRIDE_ORPHANED` | `WARNING` | `OverrideOrphanedNotice` | the receipt keeps override records no installed bundle ships an asset for at the recorded path (removed or moved upstream, moved to another path as a kind change does, or the bundle uninstalled), so their files no longer apply; not for an asset that is only not deployed or a bundle that fails to load. Reported by every sync, `--check` included | message: each `<bundle>:<asset>`, a moved one followed by `(<old kind> <old path> is now <new kind> <new path>)`; `target_files`: each record's override path (both sorted by bundle, then asset); `fix`: `uv run devkit override list`; `[DETAIL]`: `uv run devkit override remove <bundle>:<asset>` for each override whose bundle is installed; `what_to_report`: re-create under the asset's current bundle or drop |
| `OVERRIDE_SYNC_DEFERRED` | `NOTICE` | `OverrideSyncDeferredNotice` | `override accept` under `override_drift = "block"` recorded the baseline without synchronizing because other deployed overrides still drift; `sync --check` may report pending work until the last accept | message: the remaining overrides; `fix` and `[DETAIL]`: their `override diff` and `override accept` commands, as for `OVERRIDE_DRIFT` |
| `PROJECTION_NOT_IGNORED` | `WARNING` | `ProjectionNotIgnoredNotice` | desired native files are untracked and lack effective ignore coverage | total and up to ten paths; add exact-file ignore patterns and resolve negations |
| `PROJECTION_TRACKED` | `WARNING` | `ProjectionTrackedNotice` | desired or previously owned native files are indexed | total and up to ten paths; review literal-path `git rm --cached` advice; no automatic index edit |
| `PROJECTION_GIT_CHECK_FAILED` | `WARNING` | `ProjectionGitCheckFailedNotice` | Git inspection could not run | repair repository access, then rerun sync |
| `MANAGED_FILE_STRAY` | `WARNING` | `StrayFilesNotice` | files under `.devkit/managed/` that neither the receipt nor the inventory owns | `target_files`: the files; `what_to_report`: move project-owned files out of the managed root |
| `GATE_HOOK_PRESERVED` | `WARNING` | `HookPreservedNotice` | an existing regular Git hook was preserved and chained during automatic installation | `details`: adapter path and unchanged executable mode; reported once when moved |
| `GATE_HOOK_INSTALL_SKIPPED` | `WARNING` | `HookInstallSkippedNotice` | automatic hook installation could not safely run | `details`: reason code and paths; `fix`: remediation |
| `STATUS_CHECK_EXTENSION_FAILED` | `WARNING` | `StatusCheckExtensionFailedNotice` | discovery, load, execution or result validation of an optional `devkit.status_checks` provider failed | message: provider name and target (or discovery); `what_to_report`: report the failure to the provider package maintainer; core status and later checks remain available |
| `CONTEXT_DOCUMENTS_EXTENSION_FAILED` | `WARNING` | `ContextDocumentsExtensionFailedNotice` | a `devkit.context_documents` provider failed to load, raised or returned anything but a pair of sequences of safe workspace-relative directories; `devkit get-context` still lists the declared directory and carries the warning under its `notices` | message: the entry point and the problem; `what_to_report`: the entry point whose directories are left out |
| `POST_SYNC_EXTENSION_FAILED` | `WARNING` | `PostSyncExtensionFailedNotice` | a post-sync extension raised an exception other than an advisory (`SystemExit` included) or returned something other than a list, or the group's entry points could not be listed (named `discovery`) | `details`: the hook; `what_to_report`: the failure |
| `PRESENTATION_LANGUAGE_UNSUPPORTED` | `WARNING` | `PresentationLanguageUnsupportedNotice` | a shared or local `[presentation] language` other than `auto`, `en` or `ko` fell back to `en`; also returned by `devkit status` and `devkit config show` | `target_files`: the configuration file; `fix`: the accepted values and the file |
| `ASSET_UNPROJECTED` | `NOTICE` (brief) | `UnprojectedNotice` | a skill or subagent has no variant for a selected agent and was not projected | message: each `<bundle>:<asset> (<agent>)`; `target_files`: `.devkit/config.toml` (where the project narrows `agents`); `[DETAIL]`: the remedies |
| `BUNDLE_UNSELECTED` | `NOTICE` | `BundleUnselectedNotice` | installed bundles the project neither selected nor opted out of, reported once per clone when they appear (recorded in `.devkit/transient/seen-bundles.json`); never by `sync --locked`, which restores a committed selection | `fix`: `uv run devkit add <bundle>` for one bundle, else `uv run devkit status --bundles`; one `[DETAIL]` per bundle with its exact `uv run devkit add` command and presets |
| `HARNESS_ENGINE_MISSING` | `WARNING` | `HarnessEngineMissingNotice` | deployed `rule`, `gate` or `workflow` assets in an installation with no `devkit.commands` entry point named `rules`, `gate` or `workflow` (devkit-agt not installed); the assets are deployed as selected. Also in `devkit status` `notices` | message: each bundle with its kinds; `[DETAIL]`: one line per bundle; `fix`: the install directive that adds `devkit-agt` (shared with `HARNESS_COMMAND_UNAVAILABLE`, [core reference](core.md)) |
| `BUNDLE_AUTO_SELECTED` | `NOTICE` | `BundleAutoSelectedNotice` | auto-selected bundles of packages other than the first-party `devkit-dist` and `devkit-agt` that the sync deploys with their default preset and the previous receipt does not record | `fix`: `uv run devkit remove <bundle>` (opts out) for one bundle, else `uv run devkit status --bundles`; one `[DETAIL]` per bundle with its package and preset; `what_to_report`: the bundles now deployed |
| `TOOL_VERSION_CHANGED` | `NOTICE` (brief) | `ToolVersionChangedNotice` | the receipt now records a different running tool: `devkit-dist <recorded> -> <running>`, or with both packages when the package changed (`devkit-agt 0.1.1 -> devkit-dist 0.1.1`) | — |
| `GLOBAL_SKILL_OVERLAP` | `NOTICE` | `GlobalSkillOverlapNotice` | workspace `sync` and `status`: a skill the workspace receipt and the global receipt both deploy into directories one host reads (`.claude/skills/<id>` with `~/.claude/skills/<id>`; `.agents/skills/<id>` with `~/.agents/skills/<id>` or `~/.gemini/config/skills/<id>`); nothing when the global receipt is absent or unreadable | message: the skill IDs; `[DETAIL]`: one line per skill with both paths; no fix |
| `GLOBAL_BUNDLE_DOWNGRADE` | `NOTICE` | `GlobalBundleDowngradeNotice` | `sync --global` replaced a bundle with an older version than the global receipt recorded | `[DETAIL]`: `<bundle> <recorded> -> <running>` per bundle and the environment running `devkit`; no command |
| `POST_SYNC_NOTICE` | `NOTICE` (brief) | `PostSyncNotice` | a line a post-sync extension returned | `details`: the extension |

Each class above derives from `SyncNotice` (`SYNC_NOTICE`), which is never reported on its own. A post-sync extension may also return `AdvisoryError` objects with codes of its own, or raise one; they keep their level, except that an
`ERROR` is lowered to `WARNING` (`CAP-DIST-sync-and-transactions`).

### `devkit status`

`devkit status` never writes project files. It reports the selection, opted-out built-in bundles, managed file
counts (`ok`, `missing`, `stale`, `modified`, `mode-mismatch`, `unsafe`) with the offending paths (a state's path list
appears only when it names a path), override drift of deployed assets, the guidance block state (`ok`, `missing`,
`modified`, `unowned`, `disabled`, `invalid`), seeded paths as `{"counts": {"present", "missing"}, "missing": [...]}`
(each missing entry with `bundle`, `id` and `path`; the list appears only when one is missing), a pending journal,
the recorded versus running tool version, and `host_hooks`: one entry per receipt-recorded host hook (`asset`, `event`,
`state` `ok` or `invalid`, `last_received`), checked without loading handlers; without a receipt the installation fields describe an empty installation. What
needs acting on is listed under `errors`, each an error object with exit code `1`: missing managed files and stale ones, as this clone's last sync left them behind a receipt that moved (`NOT_SYNCHRONIZED`, fix `uv run devkit sync`), edited or mode-changed managed files
(`SYNC_CONFLICT`), recorded paths that became symlinks or non-regular files (`WORKSPACE_UNSAFE`), a root
`AGENTS.md` that is a symlink, malformed or not UTF-8 while the block is managed (`WORKSPACE_UNSAFE`,
`GUIDANCE_BLOCK_INVALID`; state `invalid`), a guidance block edited by hand (state `modified`: its digest differs
from the receipt's and it is not the block a plain `devkit sync` would write; an identical one, as a merge brings
into a checkout whose receipt is Git-ignored, is `ok`, since the next sync adopts it and records its digest, while
`sync --check` and `sync --locked` still report the receipt behind) or not recorded by
the receipt and different from the block a plain `devkit sync` would write (state `unowned`), with the
`SYNC_CONFLICT` and fix `devkit sync` raises for it; an `unowned` block identical to the one sync writes is no
error, since the next sync adopts it without a write (nor is an `unowned` block while that sync cannot be planned:
the sync stops on the planning error first), a selected bundle whose package cannot be used
(`BUNDLE_PACKAGE_INVALID`) or is not installed (`SELECTION_INVALID`, as `devkit sync` raises it, for an entry of
`config.toml` or a bundle the receipt keeps deployed), a pending journal (`TRANSACTION_PENDING`, fix `uv run devkit sync --recover`) and,
under `override_drift = "block"`, override drift (`OVERRIDE_DRIFT`, `INTERACTION`: review with `uv run devkit override
diff`, then `uv run devkit override accept`), and host hook problems (the `HOST_*` code of an `invalid` `host_hooks`
entry, or `HOST_CONFIG_INVALID`; [host reference](host.md)). It exits `1`
when `errors` is nonempty, whatever their own codes, and `2` only when it cannot run (for example an unreadable
receipt or configuration). An installed package the project does not deploy that cannot be used is a
`BUNDLE_PACKAGE_INVALID` warning under `notices` (also in `devkit status --bundles`), and deployed rule, gate or workflow assets
that no installed engine runs are a `HARNESS_ENGINE_MISSING` warning there, and override drift under the default
`override_drift = "warn"` is the `OVERRIDE_DRIFT` warning `devkit sync` reports; none changes the exit code except
under `--strict`. Like every JSON-only command, status renders nothing on
stderr: its `errors` and `notices` are in the result. `devkit status` is a diagnostic report, not the readiness gate:
`uv run devkit sync --check` exiting `0` is, since it also detects the desired-state changes status misses (a preset,
`guidance_block` or installed-package change without a sync, a removed guidance block, a missing receipt) (`CAP-DIST-sync-and-transactions`).

Optional installed packages contribute read-only checks through `devkit.status_checks`. Each callable accepts
`root: Path` and returns a list or tuple of `AdvisoryError` values at `WARNING` or `NOTICE`. Checks run once in
`(entry.name, entry.value)` order even without a receipt; their valid notices keep provider order and advisory
fields. Discovery, load, execution (including `SystemExit`) and whole-result validation failures add
`STATUS_CHECK_EXTENSION_FAILED`, identify the failed provider, and direct a report to its maintainer; core status
and other providers remain available. Invalid results contribute no partial notices. Interrupts propagate.

The optional harness registers `gate-hooks`, reusing `devkit gate status` hook diagnostics such as
`GATE_HOOK_ENTRY_MISSING` and `GATE_HOOKS_PATH_SET`. Status executes no gate and repairs no hook. Healthy hooks,
disabled gates, non-Git paths, and installations without a gate provider add no gate warning. Git hook notices are
separate from native `host_hooks`. These warnings retain normal/strict exit behavior and the single JSON result.

### Task approach errors

`devkit config task-approach` returns one `error` advisory and exits 2 on failure. It checks effective
checkout policy before task input. Existing file and schema errors retain their codes.

| Code | Level | Condition | Fix |
| --- | --- | --- | --- |
| `DEVELOPMENT_CONFIG_INVALID` | ERROR | The shared development table has an invalid key, type or value. | Set only `approach = "sdd"` or `approach = "adaptive-dev"` under `[development]`. |
| `CONFIG_LOCAL_KEY_FORBIDDEN` | ERROR | The local file sets development policy or another forbidden key. | Remove that local setting. |
| `ARGUMENT_INVALID` | ERROR | The JSON or request schema is invalid, including conflicting origin and value within one reference. | Supply one well-formed request with unique fields. |
| `TASK_APPROACH_UNRESOLVED` | ERROR | `TaskApproachUnresolvedError` (`INPUT_ERROR`) occurs when a continuation supplies a selector or lacks matching evidence of one active task. | Recover the live task ID and original evidence. Omit `entry`. Use a fresh ID only for a separate request. |

### Assignment errors

`devkit context` returns an advisory on refusal. The three assignment codes exit 2.

| Code | Level | Condition | Fix |
| --- | --- | --- | --- |
| `CONTEXT_UNVERIFIED` | ERROR | Absent or ambiguous match, missing confirmation, shared or mismatched caller, wrong binding Host on correction, wrong checkout or forbidden role. | Recover the verified brief and original evidence. Use `refresh --confirm` only with a distinct matching caller. |
| `CONTEXT_STALE` | ERROR | Occupied slot on bind, missing note on update or changed generation or revision. | Check the assignment again. Refresh or repeat the Host preview and review differences before retrying. |
| `CONTEXT_UNAVAILABLE` | ERROR | Inaccessible storage, nonprivate permissions or invalid record format. | Use the confirmed brief and verify the store before using notes again. |
| `PATH_UNSAFE` | ERROR | The store lies in a trackable checkout path or has an unsafe type or link. | Use the verified brief and inspect the private paths. |
| `LOCK_HELD` | ERROR | A competing read or write holds the directory or assignment lock past the ten-second timeout. | Wait for the competing operation. Recheck the version before retrying a change. |
| `ARGUMENT_INVALID` | ERROR | Invalid JSON, extra fields, partial correction, inconsistent replacement brief or unsupported flag combination. | Check the payload and flags against [assignment notes](#assignment-notes). |
| `TASK_APPROACH_UNRESOLVED` | ERROR | Continuation evidence disagrees or is incomplete. | Recover the original active task from the handoff. |

### Error codes

Every error the library raises is an `AdvisoryError`; the CLI renders it as it is. Foundation and project errors pass
through: an unreadable or invalid `.devkit/installation.json` (including paths devkit never writes) is
`ReceiptError` (`RECEIPT_INVALID`), an invalid `.devkit/config.toml` is `ConfigError` (`CONFIG_INVALID`), and
a malformed selector, query, search bound (`--limit`, `--min-score`, `--max-bytes`), workspace root
or flag combination is `ArgumentError` (`ARGUMENT_INVALID`, `INPUT_ERROR`). Remediation is in each
error's `fix`, never in its message. The others are `DistributionError` subclasses from `devkit_dist.features.distribution.models.errors`:

| Class | Code | Mode | When |
| --- | --- | --- | --- |
| `DistributionError` | `DISTRIBUTION_FAILED` | `MAINTENANCE` | the base class, raised as it is only for an internal defect of `devkit_dist.features.distribution` |
| `BundleError` | `BUNDLE_INVALID` | `INPUT_ERROR` | `bundle.toml`, a declared source or an asset header is invalid or unreadable; from `bundle validate` and `plan`, `target_files` names the bundle directory |
| `PackageError` | `BUNDLE_PACKAGE_INVALID` | `MAINTENANCE` | an installed content package registers an unusable, misnamed or duplicate bundle, or its resource module fails to import or load; `fix` names the package to upgrade or uninstall. Only a selected bundle's package (or a duplicate) is an error; any other is a `WARNING` under `notices` (`CAP-DIST-content-packages`) |
| `SelectionError` | `SELECTION_INVALID` | `INPUT_ERROR` | an unknown or unselected bundle, preset, asset or override, or a selected bundle (by `config.toml`, or deployed per the receipt) whose package is not installed. `target_files` names the argument that named it (`SELECTIONS` of `add`, `--preset` of `sync` and `bundle plan`, `BUNDLES` of `remove`, `SELECTOR` of `override`, `BUNDLE_NAME` of `get-context`, `PLAYBOOK_ID` of `playbook get`), or the file (`.devkit/config.toml`, `.devkit/installation.json`) for a selection the project records. `fix` is one exact command: `uv run devkit remove <names>` for an uninstalled selected bundle (installing its package is a `[DETAIL]`), `uv run devkit add <bundle>` for an installed bundle `get-context` finds unselected, and otherwise `uv run devkit status --bundles`, with one `[DETAIL]` per preset in the caller's own form (`uv run devkit add <bundle>:<preset>`, `uv run devkit sync --preset <bundle>:<preset>`, `uv run devkit bundle plan <source> --preset <preset>`) when a preset is unknown or has to be named |
| `GlobalAssetIneligibleError` | `GLOBAL_ASSET_INELIGIBLE` | `INPUT_ERROR` | a global selection (`sync`, `add --global`) would deploy an asset that cannot be installed outside a workspace; nothing is written, not even the installation lock or the state directory. `target_files`: `~/.config/devkit/config.toml`; `[DETAIL]`: `<bundle>:<asset> (<reason>)` per asset; `fix`: select another preset, then `devkit sync --global`; a `SelectionError` subclass |
| `PlaybookAliasAmbiguousError` | `PLAYBOOK_ALIAS_AMBIGUOUS` | `INPUT_ERROR` | `devkit playbook get <bundle>/<alias>`: more than one effective playbook header of the bundle (overrides included) declares the alias; `target_files` names the declaring playbooks; `fix`: name the exact asset ID or keep the alias on one playbook |
| `NotSynchronizedError` | `NOT_SYNCHRONIZED` | `AUTO` (`devkit sync`) | no receipt, or a context file no longer matches it |
| `ReceiptStaleError` | `RECEIPT_STALE` | `INTERACTION` | `devkit sync --locked` refused because the committed state no longer matches the installed bundles (no receipt, a changed receipt, a missing or stale guidance block, or a missing `.devkit/.gitignore`); nothing was written and the exit code is `1`. `target_files`: the committed paths that would change (the receipt, `AGENTS.md`, seeded files, `.devkit/.gitignore`); `[DETAIL]`: up to 20 planned writes; `fix`: `uv run devkit sync`, once the user agrees; `what_to_report` asks whether to run it and commit what it changes |
| `ConflictError` | `SYNC_CONFLICT` | `INTERACTION` | hand-edited or unowned files (one error names every conflicting path of a sync), or an existing override (`fix`: `uv run devkit override create <bundle>:<asset> --force`). For managed files edited by hand (`managed files were edited: ...`, from `sync` and `status` alike) `fix` keeps the edits: move the files aside, run `uv run devkit override create <bundle>:<asset>` for each asset that deploys them, then copy the edits into the override files; discarding them is the `[DETAIL]` |
| `BundleConflictError` | `BUNDLE_CONFLICT` | `INTERACTION` | two selected bundles claim one path or one projected skill directory or subagent file, or a seeded and a managed file claim one path; when two bundles collide, `what_to_report` names both and each `[DETAIL]` is the `uv run devkit remove <bundle>` that deselects one |
| `OverrideDriftError` | `OVERRIDE_DRIFT` | `INTERACTION` | `override_drift = "block"` and an override hides upstream changes: whether the override takes over the change is the user's decision. `devkit sync` raises it (exit `2`) and `devkit status` lists it under `errors` (exit `1`), with the fields of the warning above |
| `UnsafeWorkspaceError` | `WORKSPACE_UNSAFE` | `BLOCKED` | a symlink or non-regular file where devkit reads or writes, a file where a destination's directory must be, or a reserved path |
| `LockHeldError` | `LOCK_HELD` | `DEFER` | another devkit command holds the project lock; also a `devkit_core.base.errors.LockHeldError`, so catching either class catches it |
| `PendingTransactionError` | `TRANSACTION_PENDING` | `AUTO` (`uv run devkit sync --recover`) | an interrupted sync left its journal |
| `RecoveryError` | `RECOVERY_BLOCKED` | `HALT` | the journal is unusable (one an earlier devkit wrote, without a `directories` entry, is refused with a `fix` to run `sync --recover` with that version or roll back by hand), or later edits block its rollback |
| `GuidanceBlockError` | `GUIDANCE_BLOCK_INVALID` | `INPUT_ERROR` | the root `AGENTS.md` has malformed devkit markers or is not UTF-8 |

---

## 4. Bundles Shipped With devkit

`devkit-dist` ships a bundle named `devkit` so that the guidance about devkit travels with the CLI version it
describes: a constitution (`AGENTS.md`) with the consumption contracts and two instructions, delivered through
`devkit get-context devkit`, and one playbook, retrieved with `devkit playbook get devkit/content-snapshot` (its
deployment generates the shared `devkit-playbook` entry skill). It ships no subagent: the generic development
subagents, `role-worker` among them, ship in devkit-essential's `essential` bundle (`CAP-DIST-agent-projections`). It names no
harness command as a directive. It is auto-selected with its default and only preset, `core`, which adds nothing to
`AGENTS.md`; `uv run devkit remove devkit` opts out. The sources live in `packages/devkit-dist/src/devkit_dist/bundles/devkit/bundle/` and are the
consumer-facing mirror of these documents; keep them in step.

| Asset | Kind | Read before |
| --- | --- | --- |
| `consumption` | instruction | Using, changing or troubleshooting devkit-managed assets: context loading, playbooks, overrides, selection and the sync/receipt lifecycle. |
| `in-repo-bundle` | instruction | Adding repository-specific assets or choosing an asset's kind: the decision tree of asset kinds, and shipping the assets as a bundle installed from the same repository. |
| `content-snapshot` | playbook | Copying a shared private content provider into the repository and refreshing the copy. |

`devkit-agt` ships the `harness` bundle (`CAP-DIST-content-packages`), auto-selected wherever it is installed: a
constitution with the rules-and-gates and snapshot-gate contracts and the guidance for the harness. Its default
preset `core` adds nothing to `AGENTS.md`; the opt-in preset `run` (`uv run devkit add harness:run`) adds the
guidance fragment `run-pointer`, one `AGENTS.md` line that sends agents to `devkit run` for tests, linters and type
checks and to the `devkit-run` instruction. The opt-in preset `shared-code` adds three rules for a project that marks
its shared code; see [devkit_agt.features.shared](shared.md). Its sources live in `packages/devkit-agt/src/devkit_agt/bundles/harness/bundle/`.

| Asset | Read before |
| --- | --- |
| `harness-consumption` | Running, configuring or troubleshooting rules, commit gates or delivery workflows: their configuration tables, the `devkit-workflow` entry skill, `devkit rules`, `devkit gate` and snapshot gates. |
| `harness-assets` | Adding or testing a rule, gate or workflow asset, including the rules of an in-repository bundle in Git snapshot gates. |
| `devkit-run` | Running tests, linters or type checks directly, or setting up recipes for them: `devkit run` and its output; see [devkit_agt.features.compact](compact.md). |

Bundles shipped by `devkit-dist` or `devkit-agt` count as built in (`builtin` in `devkit status --bundles` and
`devkit status`). The other built-in bundles are documented with the module whose engine they use, but each lives in
a data-only resource module whose `__init__.py` imports nothing, so discovering it never imports that engine (a
failing engine import cannot make the bundle unusable):

| Bundle | Wheel | Resource module | Selection | Contents |
| --- | --- | --- | --- | --- |
| `advisory` | `devkit-dist` | `devkit_dist.bundles.advisory` | Auto-selected (`core`); `devkit add advisory:python` for Python repositories | Agent Advisory Protocol guides and, in `python`, `RULE-advisory-unique-code` (run by the rule engine of `devkit-agt`); see [devkit.advisory](advisory.md). |
| `context-reminder` | `devkit-dist` | `devkit_dist.bundles.context_reminder` | Opt in with `devkit add context-reminder` | [Codex compaction reminder](host.md#compaction-reminder). |
| `git-commits` | `devkit-dist` | `devkit_dist.bundles.git_commits` | Opt-in: `devkit add git-commits` | Commit message conventions and their `AGENTS.md` pointer; see [devkit_agt.features.gate](gate.md#built-in-git-commits-bundle). |
| `authoring` | `devkit-agt` | `devkit_agt.bundles.authoring` | Opt-in: `devkit add authoring` (`all`), or one of the presets `skill-authoring`, `agent-guide-authoring` | Size rules and restructuring playbooks for skills and agent guides, the `agent-asset-writing` instruction and its wording rule; see [devkit_agt.features.rules](rules.md#built-in-authoring-bundle). |
| `harness` | `devkit-agt` | `devkit_agt.bundles.harness` | Auto-selected (`core`); `devkit add harness:run` for the `AGENTS.md` pointer, `harness:shared-code` for the shared code rules | The harness guidance above. |

---

## 5. Specifications

- `ARCH-05-4-distribution-components`: principles, architecture units, module layout and library surface.
- `CAP-DIST-manifest-spec`: `bundle.toml` schema 1, asset kinds, presets and validation.
- `CAP-DIST-content-packages`: the content wheel contract, installation, upgrades and dependency boundaries.
- `CAP-DIST-workspace-ownership`: workspace layout, ownership categories, the guidance block, seeded files and override drift.
- `CAP-DIST-sync-and-transactions`: the receipt, the selection model, and the transaction engine (lock, journal, recovery, post-sync extensions).
- `CAP-DIST-agent-projections`: projection matrix and role contracts for Codex, Claude Code and Antigravity.
- `CAP-DIST-working-context` covers local assignment notes and their limits.
- `CAP-DIST-context-and-playbooks`: `get-context`, the skill prerequisite, and playbook search/exact retrieval.
- `CAP-DIST-in-repo-bundles`: repository-owned assets as a content package installed from the same repository.
- `ARCH-08-2-resource-taxonomy`: guidance taxonomy and naming standards.

## Configurable Markdown templates

For instruction, guidance, document and skill assets, `name.md.jinja` renders to `name.md`; ordinary Markdown stays
literal. A skill directory contains exactly one of `SKILL.md` or `SKILL.md.jinja`; native projections always expose
`SKILL.md`.
Declare typed `[variables.<identifier>]` inputs in `bundle.toml` and set project values under
`[bundles.<bundle>.variables]` in `.devkit/config.toml`, then `devkit sync`. Templates use `{{ vars.language }}`.
The engine loads only during rendering. See `CAP-DIST-manifest-spec` for syntax and restrictions and
`CAP-DIST-sync-and-transactions` for input resolution, overrides and receipt behavior.


## Checkout-local preferences

Edit ignored `.devkit/config.local.toml` for `[playbooks]` search preferences and
`[bundles.<bundle>.variables]` scalar inputs. `devkit config show` shows values and source paths.
Governance and bundle selection remain shared.

Personal rendering may change only ignored untracked human-readable asset kinds, preserving canonical receipt,
guidance and seeds. Details and persistence behavior: `CAP-DIST-sync-and-transactions`.

| Code | Exit | Action |
| --- | --- | --- |
| `CONFIG_LOCAL_KEY_FORBIDDEN` | 2 | Remove the local governance/selection/unknown key. |
| `CONFIG_LOCAL_NOT_IGNORED` | 2 | Untrack the named personal path and correct its effective ignore rule. |
| `CONFIG_LOCAL_RENDER_FORBIDDEN` | 2 | Remove the local variable or separate its shared template use. |
| `CONFIG_LOCAL_RENDER_STALE` | 1 | Run `devkit sync --locked` to refresh local evidence and output without changing committed files; run a plain sync and commit its changes only when it reports `RECEIPT_STALE`. |
| `CONFIG_LOCAL_CHANGED` | 1 | Finish concurrent configuration edits and rerun sync. |

Set `[presentation] language = "ko"` in shared config or ignored `.devkit/config.local.toml` for approval text.
Approval requests read the preference each time. Supported values are `auto` (English for approvals), `en` and `ko`.
`devkit config show` reports the requested and resolved language, source and fallback.
Another string falls back to `en` with a `PRESENTATION_LANGUAGE_UNSUPPORTED` warning from `devkit sync`,
`devkit status` and `devkit config show`. Run `devkit sync` to refresh templates whose variables declare
`default_from = "presentation.language"`. Explicit variables take precedence (`CAP-DIST-sync-and-transactions`).
Host-owned controls and the conversation language remain outside this setting.

## Bundle source snapshots

Snapshot a complete supported provider from an accessible local checkout:

    uv run devkit bundle snapshot /checkout/team-assets --to tools/team-assets-copy --package team-assets-copy

This JSON-only command creates a distinct editable local content package, version 0.0.0, containing every bundle
entry point with original bundle versions and source bytes/modes. It emits schema-1 snapshot.json with source
identity, optional verified commit, per-file hashes and one canonical aggregate. It records no source paths,
remote URLs, credentials or timestamps. The provenance file excludes its own payload hash; the aggregate excludes
its own digest.

The supported source has static project metadata, empty runtime dependencies, only devkit.bundles entry points,
ordinary Hatch src package mappings and inert resource initializers. All variants, templates, constitutions,
bundle-local helpers and named license files are retained. Static runtime Python imports may use stdlib or the
public API prefixes `devkit_core.base`, `devkit_core.core`, `devkit.advisory`, `devkit_cli`, `devkit_agt.features.rules`, `devkit_agt.features.gate`; relative helpers must resolve inside copied files.
Rule test modules retain their consumer test-environment requirements and are not runtime-import preflight inputs.
Hook handlers support the documented observe handler; external handlers and workflow plugin references refuse.
No Python, handler or build code is executed during inspection. The import subset is not a security sandbox or
proof of arbitrary runtime behavior.

Follow returned conditional provider-removal/editable-install actions. Skip direct removal when absent; use --dev
only for a direct dev-group declaration and the actual owning group otherwise. Resolve remaining transitive origin
requirements explicitly, then use normal selection/sync. The command edits none of the
consumer dependency metadata, lock, config, receipt, overrides or Git. Runtime/harness/build dependencies remain
separately installed. Keep consumer adaptations in project overrides, not generated snapshot sources.

    uv run devkit bundle refresh tools/team-assets-copy --source /checkout/team-assets
    uv run devkit bundle refresh tools/team-assets-copy --source /checkout/team-assets --expect <current-digest> --candidate <reviewed-candidate-digest>

Preview (neither digest) is read-only. Apply requires both returned digests; giving only one is
`ARGUMENT_INVALID`. Apply refuses authored source changes/additions and unknown
provenance, and stages/validates before replacement. A reported write/validation failure restores the prior
package when recovery is possible. Derived __pycache__ and pyc files are excluded from drift; unchanged input
writes nothing. Changed entry-point metadata returns an explicit package reinstall command, and removed selected
bundles return explicit deselection commands before sync. Existing duplicate-provider refusal and override drift
behavior remain in force.

Results name status/code, destination, local package, all bundle versions, current/candidate digests,
added/modified/removed paths, packaging_changed, removed_selected and actions with stable codes/commands.
Statuses are created, preview, updated and unchanged; preview may have empty changes. Both operations support
the normal workspace-root option, and destinations are relative to that consumer root.

| Code | Exit | Action |
| --- | --- | --- |
| `BUNDLE_SNAPSHOT_UNSUPPORTED` | 2 | Use a static content-only provider within the documented import/layout subset; install runtime dependencies separately. |
| `BUNDLE_SNAPSHOT_INVALID` | 2 | Correct the source/provenance or choose an unlinked, non-overlapping destination inside the consumer root. |
| `BUNDLE_SNAPSHOT_CONFLICT` | 2 | Preserve authored edits, restore generated sources and preview again; apply both returned digests. |
| `BUNDLE_SNAPSHOT_WRITE_FAILED` | 2 | Resolve the filesystem failure; preserve a reported recovery backup before retrying. |
