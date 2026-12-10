# Adaptive kernel commands

Syntax, output and codes of the four `devkit adaptive` kernel command groups: `extensions`, `plan`, `boundary` and
`context`. `CAP-DLV-adaptive-kernel` owns their behavior, `CAP-DLV-adaptive-development` owns when the `/adaptive-dev`
coordinator uses them, and DESIGN-adaptive-extension-schema owns the extension file, the project table, the check
environment and the boundary and plan file formats. The commands dispatch no agent and run no check.

## Usage

Install devkit-adaptive and run the commands from any worktree of the repository; they require no approach value.

```bash
uv run devkit adaptive extensions show                         # merged extension of the selected bundles and the project
uv run devkit adaptive extensions check --resolve-commands     # validate everything; also resolve each argv[0]
uv run devkit adaptive extensions check --bundle path/to/bundle-src  # an unsynced bundle source alone
uv run devkit adaptive plan --tier task --task engine-physics  # task-tier checks for a recorded task
uv run devkit adaptive plan --tier batch --base main           # batch checks, roles and document targets since main
uv run devkit adaptive plan --tier gate:playtest --paths src/engine/physics.gd
uv run devkit adaptive boundary snapshot --task engine-physics --scope src/engine/ --commit --worktree ../game-wt-physics
uv run devkit adaptive boundary check                          # overlapping recorded scopes
uv run devkit adaptive boundary audit --task engine-physics    # the returned task against its snapshot
uv run devkit adaptive boundary list
uv run devkit adaptive boundary clear --task engine-physics
uv run devkit adaptive context check                           # .devkit/adaptive-dev.md structure and freshness
```

Every command takes `-w/--workspace-root` (default: the project containing the current directory), `--format
text|json` and the shared output options `-q`, `-v` and `--strict`.

| Command | Flag | Value | Effect |
| --- | --- | --- | --- |
| `extensions show`, `extensions check`, `plan`, `context check` | `--bundle` | bundle source directory | Read only `<dir>/bundle.toml` and `<dir>/adaptive/extension.toml`: no receipt, project configuration or project needed; paths print as `<dir>/<rel>` |
| `extensions check` | `--resolve-commands` | flag | Also require each check's `argv[0]` to resolve on `PATH`, and each `bundle:` element to name an existing file |
| `plan` | `--tier` | `task`, `batch` or `gate:<name>` | The tier whose checks and roles are listed; an undeclared gate name is `ARGUMENT_INVALID`, exit `2` |
| `plan` | `--paths` | path... | The changed paths, given literally; writes no file and sets no check environment |
| `plan` | `--base` | revision | Changed paths of `<rev>..HEAD` plus the current worktree's uncommitted and untracked paths |
| `plan` | `--task` | task ID | The recorded HEAD of the task's boundary record as base and the audit's changed paths; when HEAD does not descend from the recorded HEAD, warns `ADAPTIVE_BOUNDARY_VIOLATION` that committed paths are not included (exit `0`) |
| `boundary snapshot` | `--task` | task ID | The task to record; matches `^[a-z0-9][a-z0-9-]{0,39}$` |
| `boundary snapshot` | `--scope` | prefix... | Literal whole-segment path prefixes the task may change; `.` covers the worktree; normalized lexically without resolving symbolic links; a glob character, an empty entry or a path that escapes the worktree is `ARGUMENT_INVALID`, exit `2` |
| `boundary snapshot` | `--commit` | flag | Grant the task commit authority |
| `boundary snapshot` | `--worktree` | path | The task worktree to record |
| `boundary snapshot` | `--replace` | flag | Record a task that already has a record again |
| `boundary audit`, `boundary clear` | `--task` | task ID | The recorded task to audit or remove |
| `context check` | `--path` | file | The current-context record (default `.devkit/adaptive-dev.md`) |

`plan` takes exactly one of `--paths`, `--base` and `--task`. A rename counts under both names.

## Output

### `extensions show`

```text
[SOURCE: game kind=bundle path=.devkit/managed/game/adaptive/extension.toml]
[ROLE: implementer source=kernel base=implementer extends=- file=.devkit/managed/adaptive-dev/roles/implementer.md]
[ROLE: engine-implementer source=game base=implementer extends=implementer file=.devkit/managed/game/roles/engine-implementer.md]
[CHECK: engine-lint tier=task source=game paths=src,scenes timeout=120 argv="python3 .devkit/managed/game/scripts/engine_lint.py"]
[GATE: playtest source=game roles=play-critic]
[ROUTE: when="observation work" read=.devkit/managed/game/references/play-evidence.md source=game]
[ENTRY_READ: .devkit/managed/game/references/phases.md]
[HUB_ONLY: project.godot]
[DOCS_IGNORE: assets]
[HEADING: "Play evidence index"]
[DISABLED: play-critic]
```

Lines come in merge order: sources by bundle name, each file's entry order, then the project table; a gate's checks
follow its `GATE` line with `tier=gate:<name>`. JSON keys: `sources` (`name`, `kind`, `path`), `roles` (`id`,
`source`, `base`, `extends`, `file`, `description`), `checks` (`task`, `batch`; each `id`, `source`, `tier`, `argv`,
`paths`, `timeout`), `gates` (`name`, `source`, `description`, `roles`, `checks`), `boundary.hub_only`, `docs.ignore`,
`entry.read`, `entry.routes` (`when`, `read` or `skill`, `source`), `current_context.headings`, `disabled`,
`notices`. An invalid or conflicting extension prints its findings and no merged result, exit `1`.

### `extensions check`

```text
[EXTENSIONS: result=fail sources=game,project findings=2]
```

JSON keys: `result` (`pass` or `fail`), `sources`, `findings` (the count), `errors` (one advisory per finding),
`notices`. Exit `1` when any finding is reported.

### `plan`

For each matching check, in merge order: its `id`, `source`, mapped `argv`, `timeout` and, with `--base` or `--task`,
its `env`:

| Variable | Value |
| --- | --- |
| `DEVKIT_ADAPTIVE_BASE` | Full commit ID of the base: the recorded HEAD for `--task`, the resolved `--base` revision otherwise |
| `DEVKIT_ADAPTIVE_CHANGED` | Absolute path of the changed-path file `<git-common-dir>/devkit-adaptive/plan/<key>.changed`, keyed by the task ID or `batch-<base commit>` |

Then the tier's roles (`task`: none; `batch`: `reviewer` and `documenter` with their overlays; `gate:<name>`: the
gate's roles) and, for `batch`, `documents` (each changed path with its owning documents, `{path, owners: [{id,
path}]}`) and `uncovered` (changed paths no current document's `entrypoints` and no `docs.ignore` prefix covers,
excluding documents and `.devkit/adaptive-dev.md`; a document file deleted from `docs/` or `specs/` counts as a
document). The same inputs give byte-identical output.

### `boundary`

`snapshot` prints the recorded snapshot; `check` prints each overlapping pair of recorded scopes; `audit` prints each
finding with its kind (`outside-scope`, `hub-only`, `commit-not-granted`, `dirty-at-assign-changed`,
`head-not-descendant`); `list` prints each recorded task with its scope, worktree, HEAD and dirty state and makes no
agent liveness claim; `clear` prints the removed task. Records live under
`<git-common-dir>/devkit-adaptive/boundary/`; the commands change no tracked file, index or worktree status.

### `context check`

Reports each missing record, kernel or extension heading and `Source:` line, a `Source:` value that is not a
hexadecimal commit ID of at least 7 digits (abbreviated or full; `HEAD` or a branch name is invalid), and the staleness warning. The kernel
headings, in order, are `Goal and intended usage`, `Retained decisions and current choices`, `Documents`, `Run and
verify`, `In flight`, `Open questions and limitations` and `Next useful action`; `extensions show` lists the extension
headings.
In JSON, `stale` is `null` when staleness was not evaluated, and `commit` is the commit to record whenever the
result names one (stale, or a non-hexadecimal `Source:` value) and `null` otherwise.

### Exit codes

| Exit | Meaning |
| --- | --- |
| `0` | Success, warnings included |
| `1` | A finding, or a warning under `--strict` |
| `2` | The command could not run |

## Configuration

`[tool.devkit-adaptive]` in `.devkit/config.toml` takes the extension file's keys without `schema`, with project
roles that `extends` a kernel role, plus `disable` (role, check or gate IDs removed after the merge). The keys,
types and defaults are in DESIGN-adaptive-extension-schema.

## Codes

| Code | Level | Condition | Fix |
| --- | --- | --- | --- |
| `ADAPTIVE_REPOSITORY_UNSUPPORTED` | error, exit `2` | The workspace root is in no Git work tree | Run the command inside a Git worktree, or pass `-w` |
| `ADAPTIVE_WORKTREE_UNAVAILABLE` | error, exit `2` | `--worktree` or a recorded worktree is not a present worktree of the repository | Pass an existing worktree of the repository |
| `ADAPTIVE_REVISION_UNRESOLVED` | error, exit `2` | `--base` resolves to no commit, or HEAD is unborn | Pass a revision that resolves to a commit |
| `ADAPTIVE_EXTENSION_INVALID` | finding, exit `1` | `extensions check`: an unknown schema version, missing referenced document, unknown role base or `extends` target, task-tier entry that is not a command, or `disable` ID naming no entry; `show` and `plan` refuse on it | Correct the named entry in the bundle's `adaptive/extension.toml` or in `[tool.devkit-adaptive]`, then rerun `extensions check` |
| `ADAPTIVE_EXTENSION_CONFLICT` | finding, exit `1` | Two entries, in one source or two, define one role ID (a kernel role ID included), one gate name, one check ID in a tier or gate, or one route condition | Rename the project entry, or `disable` the bundle entry and add the project's own |
| `ADAPTIVE_COMMAND_UNRESOLVED` | finding, exit `1` | `extensions check --resolve-commands`: a check's `argv[0]` is not found, or a `bundle:` file is missing | Install the command or put it on `PATH`, run `devkit sync` for a missing bundle script, or disable the check |
| `ADAPTIVE_PROJECT_CHECK_MISSING` | warning | `plan --tier batch` finds no batch check sourced from the project | Declare the project's complete verification as a `[[tool.devkit-adaptive.checks.batch]]` entry |
| `ADAPTIVE_BOUNDARY_EXISTS` | error, exit `1` | `boundary snapshot` of a recorded task without `--replace` | Pass `--replace`, or choose another task ID |
| `ADAPTIVE_BOUNDARY_UNKNOWN` | error, exit `1` | `boundary audit`, `boundary clear` or `plan --task` names an unrecorded task | Run `boundary list` for the recorded IDs, or record the task with `boundary snapshot` |
| `ADAPTIVE_BOUNDARY_RECORD_INVALID` | warning | A boundary record cannot be parsed; the command continues with the others | Record the task again with `boundary snapshot --replace`, or remove it with `boundary clear` |
| `ADAPTIVE_SCOPE_OVERLAP` | finding, exit `1` | `boundary check`: two recorded scopes overlap | Narrow one scope with `boundary snapshot --replace`, or sequence the tasks |
| `ADAPTIVE_BOUNDARY_VIOLATION` | finding, exit `1`; warning from `plan --task` | `boundary audit` found at least one finding; `plan --task` found a HEAD that does not descend from the recorded HEAD, so committed paths are not included | Return the task for a bounded repair that reverts the named change, or record a wider scope first; for the `plan` warning, run `boundary audit --task <id>` |
| `ADAPTIVE_CONTEXT_INVALID` | finding, exit `1` | `context check`: the record, a kernel or extension heading, or the `Source:` line is missing, or the `Source:` value is not a hexadecimal commit ID | Restore the headings and `Source:` line from the adaptive-dev current-context template; for a non-hexadecimal `Source:` value, record the commit the fix and the JSON `commit` field name |
| `ADAPTIVE_CONTEXT_STALE` | warning | `context check`: a commit after `Source` changed a path other than the record, or the hexadecimal `Source` resolves to no commit or is not an ancestor of HEAD | Update the current context and record the landed commit the fix names on its `Source:` line |

Codes of other packages pass through unchanged, among them `ARGUMENT_INVALID` and `GIT_FAILED`.

## Library

`devkit_adaptive.features.extensions.usecases.resolve.ResolveExtensionsUseCase().execute(root, bundle=None)` returns
the merged `Extensions`, or raises `ExtensionsRefused` whose `findings` hold every invalid item, conflict and
unresolved command.
