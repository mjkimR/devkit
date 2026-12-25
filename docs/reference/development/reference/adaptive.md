# Adaptive kernel commands

Syntax, output and codes of the four `devkit adaptive` kernel command groups: `extensions`, `plan`, `boundary` and
`context`. `CAP-DLV-adaptive-kernel` owns their behavior, `CAP-DLV-adaptive-development` owns when the `/adaptive-dev`
coordinator uses them, and `DESIGN-adaptive-extension-schema` owns the extension file, the project table, the check
environment and the boundary and plan file formats. The commands dispatch no agent and run no check.

## Usage

### Find or resume shared work

Upgrade older readers and fixers before editing a mixed tree. Use `devkit docs list proposal spec --all-namespaces -n 0`.
Add `--history` for completed and returned attempts. Filter the joined view by state and current or former
milestone. Include unassigned requests. Find a former ID in pickup evidence and follow reciprocal return
links. Check `git log --fixed-strings --grep=<original-ID> <base>` for dispositions.

Follow `shared-backlog` before pickup. On a stale base or lost acknowledgment, compare the published
proposal ID, revision, task and project. Reuse an exact result, rebuild on an unchanged owner or
stop at competing evidence. Open the verification file relative to the workspace before relying on
a transferred completion. A paused task resumes using the original evidence despite a changed default.
Immediate work can proceed without a workspace.

Select both sets of guidance with `uv run devkit add development`. For command access alone, install devkit-development and run the commands from any worktree of the repository; they require no approach value.

```bash
uv run devkit adaptive extensions show                         # merged extension of the selected bundles and the project
uv run devkit adaptive extensions check --resolve-commands     # validate everything; also resolve each argv[0]
uv run devkit adaptive extensions check --bundle path/to/bundle-src  # an unsynced bundle source alone
uv run devkit adaptive plan --tier task --task engine-physics  # task-tier checks for a recorded task
uv run devkit adaptive plan --tier batch --base main           # batch checks, roles and document targets since main
uv run devkit adaptive plan --tier gate:playtest --paths src/engine/physics.gd
uv run devkit adaptive boundary snapshot --task engine-physics --scope src/engine/ --commit --worktree ../game-wt-physics
uv run devkit adaptive boundary snapshot --task engine-physics --replace  # after merging the base: new HEAD, rest kept
uv run devkit adaptive boundary check                          # overlapping scopes within one worktree
uv run devkit adaptive boundary audit --task engine-physics    # the returned task against its snapshot
uv run devkit adaptive boundary list
uv run devkit adaptive boundary clear --task engine-physics
uv run devkit adaptive context check                           # .devkit/adaptive-dev.md structure and freshness
```

Every command takes `-w/--workspace-root` (default: the project containing the current directory), `--format
text|json` and the shared output options `-q`, `-v` and `--strict`.

| Command | Flag | Value | Effect |
| --- | --- | --- | --- |
| `extensions show`, `extensions check`, `plan`, `context check` | `--bundle` | bundle source directory | Read only `<dir>/bundle.toml` and `<dir>/adaptive/extension.toml`, with no receipt, project configuration or other bundle; paths print as `<dir>/<rel>`. Only `extensions show`, `extensions check` and `plan --paths` without `-w` need no project; `context check --bundle` and `plan --bundle --base` or `--task` still need the Git project |
| `extensions check` | `--resolve-commands` | flag | Also require each check's `argv[0]`, and only `argv[0]`, to resolve on the running machine: a bare name must be on `PATH`, a path containing `/` must be an executable file, and a mapped `bundle:` `argv[0]` must name an existing file. A missing `bundle:` file, in any element, is `ADAPTIVE_EXTENSION_INVALID` with or without this flag |
| `plan` | `--tier` | `task`, `batch` or `gate:<name>` | The tier whose checks and roles are listed; an undeclared gate name is `ARGUMENT_INVALID`, exit `2` |
| `plan` | `--paths` | path... | The changed paths, given literally; writes no file and sets no check environment |
| `plan` | `--base` | revision | Changed paths of `<rev>..HEAD` plus the current worktree's uncommitted and untracked paths |
| `plan` | `--task` | task ID | The recorded HEAD of the task's boundary record as base and the audit's changed paths; when HEAD does not descend from the recorded HEAD, warns `ADAPTIVE_BOUNDARY_VIOLATION` that committed paths are not included (exit `0`) |
| `boundary snapshot` | `--task` | task ID | The task to record; matches `^[a-z0-9][a-z0-9-]{0,39}$` |
| `boundary snapshot` | `--scope` | entry... | Paths the task may change: a literal whole-segment prefix (`.` covers the worktree; normalized lexically without resolving symbolic links) or, with `*`, `?` or `[`, a pattern (`**` a whole segment for zero or more segments, the others within one segment, case-sensitive; a pattern also covers everything below a directory it matches). An empty entry, a literal path that escapes the worktree and a malformed pattern are `ARGUMENT_INVALID`, exit `2`; a record holding a pattern is `schema` 2. Required unless `--replace` keeps a record; given with it, the entries replace the whole recorded scope |
| `boundary snapshot` | `--commit`, `--no-commit` | flag | Grant or revoke the task commit authority; without either, not granted, or the recorded authority under `--replace` |
| `boundary snapshot` | `--worktree` | path | The task worktree to record; without it, the recorded worktree under `--replace`, else the one containing the workspace root |
| `boundary snapshot` | `--replace` | flag | Record a task that already has a record again: keep each recorded field not restated and the dirty-at-assignment digests, and record the current HEAD. An unparseable record keeps nothing and warns `ADAPTIVE_BOUNDARY_RECORD_INVALID`; for a fresh dirty set, run `boundary clear` and snapshot again |
| `boundary audit`, `boundary clear` | `--task` | task ID | The recorded task to audit or remove |
| `context check` | `--path` | file | The current-context record (default `.devkit/adaptive-dev.md`) |

`plan` takes exactly one of `--paths`, `--base` and `--task`. A rename counts under both names.

### Reviewing choices in notes

The Host interprets optional links under `CAP-DLV-adaptive-development#dependent-choices`.
For example, a note can say “Import duration — under one second” and “Defer cancellation.
Depends on Import duration.” Another note can say “Omit progress because we rely on
the Import duration estimate in notes/import.md.”

If imports take a minute, a report could read “In notes/import.md, deferring cancellation leaves
users waiting without a way to stop. In notes/ui.md, omitting progress leaves them without
feedback. Both depend on Import duration in notes/import.md. I checked only those two notes.”

With only a vague mention and a broken link, report “Zero confirmed choices in notes/ui.md.
The toolbar comment is a possible match. I could not check the link to missing.md.”

## Output

### `extensions show`

```text
[SOURCE: game kind=bundle path=.devkit/managed/game/adaptive/extension.toml]
[ROLE: implementer source=kernel base=implementer extends=- file=.devkit/managed/development/adaptive/roles/implementer.md]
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

```text
[CHECK: engine-lint tier=task source=game paths=src,scenes timeout=120 argv="python3 .devkit/managed/game/scripts/engine_lint.py"]
[ENV: engine-lint DEVKIT_ADAPTIVE_BASE=<commit> DEVKIT_ADAPTIVE_CHANGED=<git-common-dir>/devkit-adaptive/plan/<key>.changed]
[ROLE: reviewer source=kernel base=reviewer extends=- file=.devkit/managed/development/adaptive/roles/reviewer.md]
[DOCUMENT: src/engine/physics.gd owners=CAP-GAME-physics files=docs/behavior/capabilities/game/CAP-GAME-physics.md]
[UNCOVERED: scenes/level1.tscn]
[PLAN: tier=batch input=base task=- base=<commit> head=<commit> changed=2 changed_file=<path> checks=1 roles=2 documents=1 uncovered=1 document_index=yes]
```

Each matching check prints a `CHECK` line, in merge order, with its `id`, `source`, mapped `argv` and `timeout`; with
`--base` or `--task` an `ENV` line with its environment follows it:

| Variable | Value |
| --- | --- |
| `DEVKIT_ADAPTIVE_BASE` | Full commit ID of the base: the recorded HEAD for `--task`, the resolved `--base` revision otherwise |
| `DEVKIT_ADAPTIVE_CHANGED` | Absolute path of the changed-path file `<git-common-dir>/devkit-adaptive/plan/<key>.changed`, keyed by the task ID or `batch-<base commit>` |

Then the tier's roles (`task`: none; `batch`: `reviewer` and `documenter` with their overlays; `gate:<name>`: the
gate's roles) and, for `batch`, `documents` (each changed path with its owning documents, `{path, owners: [{id,
path}]}`) and `uncovered` (changed paths no current document's `entrypoints` and no `docs.ignore` prefix covers,
excluding documents and `.devkit/adaptive-dev.md`; a document file deleted from `docs/` or `specs/` counts as a
document, a hidden one does not). The same inputs give byte-identical output.

Text lines come in that order: `CHECK` and its `ENV`, then one `ROLE` line per role followed by its overlays, then
`DOCUMENT` (`owners` lists the document IDs, `files` their paths) and `UNCOVERED` for `batch`, and a closing `PLAN`
summary; `documents`, `uncovered` and `document_index` appear in it for `batch` only, and `document_index=no` when
`--bundle --paths` without `-w` read no document index. JSON keys, every mapping's keys sorted: `tier`, `input` (`paths`, `base` or `task`),
`task`, `base`, `head` (`null` with `--paths`), `changed` (the sorted changed paths), `changed_file` (`null` with
`--paths`), `checks` (each `id`, `source`, `tier`, `argv`, `paths`, `timeout`, `env`), `roles` (each `id`, `source`,
`base`, `extends`, `file`, `description`, `overlays`), for `batch` `documents` (`path`, `owners`: `id`, `path`),
`uncovered` and `document_index`, then `errors` and `notices`. An invalid or conflicting extension prints its
findings and no plan, exit `1`.

### `boundary`

```text
[BOUNDARY: engine-physics scope=src/engine worktree=/abs/game-wt-physics head=<commit> commit=yes dirty_at_assign=0]
[OVERLAP: engine-physics scope=src/engine other=engine-audio other_scope=src]
[SUMMARY: tasks=2 overlaps=1]
[FINDING: src/ui/menu.gd kind=outside-scope]
[OTHER_TASK: engine-audio changed=2]
[SUMMARY: task=engine-physics base=<commit> head=<commit> commits=2 changed=5 findings=1]
[BOUNDARY: engine-physics scope=src/engine worktree=/abs/game-wt-physics worktree_state=present head=<commit> current_head=<commit> commit=yes commits=2 dirty=1 recorded_at=2026-12-10T12:44:24Z]
[SUMMARY: boundaries=1]
[CLEARED: engine-physics]
```

| Subcommand | Text lines | JSON keys besides `errors` and `notices` |
| --- | --- | --- |
| `snapshot` | One `BOUNDARY` line: the task, its scope, worktree, recorded HEAD, commit authority and the count of paths dirty at assignment | `boundary`: `schema`, `task`, `worktree`, `head`, `scope`, `commit`, `dirty_at_assign` (path to digest), `recorded_at` |
| `check` | One `OVERLAP` line per overlapping prefix pair within one worktree, then `SUMMARY` with the recorded task and overlapping task-pair counts | `tasks` (the recorded task IDs), `overlaps` (each `tasks`, the two IDs, and `pairs`, each mapping both IDs to their prefix) |
| `audit` | One `FINDING` line per finding, naming its path (or the commit for a commit finding) and its kind (`outside-scope`, `hub-only`, `commit-not-granted`, `dirty-at-assign-changed`, `head-not-descendant`), one `OTHER_TASK` line per task of the same worktree with the count of changed paths left to it, then `SUMMARY` | `task`, `worktree`, `base` (the recorded HEAD), `head`, `descendant`, `commits`, `changed_paths` (`committed`, `uncommitted`), `other_tasks` (each `task` and `paths`), `findings` (each `kind`, `path`, `commit`) |
| `list` | One `BOUNDARY` line per recorded task with its record and its observed `worktree_state`, `current_head`, `commits` and `dirty`, then `SUMMARY`; no agent liveness claim | `boundaries` (each the `snapshot` record keys plus `observed`: `worktree_state`, `current_head`, `commits`, `dirty`) |
| `clear` | One `CLEARED` line naming the removed task | `cleared` |

Tasks recorded in one worktree are audited apart: a path that only another task's scope covers, and that changed since
that task's snapshot, is left out of `changed_paths`, the findings and `plan --task`. Keep each record until every task
of the worktree is audited; clearing one turns its paths into findings of the others.

The sample stacks the output of `snapshot`, `check`, `audit`, `list` and `clear` in that order. A finding
(`ADAPTIVE_SCOPE_OVERLAP`, `ADAPTIVE_BOUNDARY_VIOLATION`) follows the lines as an error advisory, exit `1`. Records
live under `<git-common-dir>/devkit-adaptive/boundary/`; the commands change no tracked file, index or worktree status.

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
types and defaults are in `DESIGN-adaptive-extension-schema`.

## Codes

| Code | Level | Condition | Fix |
| --- | --- | --- | --- |
| `ADAPTIVE_REPOSITORY_UNSUPPORTED` | error, exit `2` | The workspace root is in no Git work tree | Run the command inside a Git worktree, or pass `-w` |
| `ADAPTIVE_WORKTREE_UNAVAILABLE` | error, exit `2` | `--worktree` or a recorded worktree is not a present worktree of the repository | Pass an existing worktree of the repository |
| `ADAPTIVE_REVISION_UNRESOLVED` | error, exit `2` | `--base` resolves to no commit, or HEAD is unborn | Pass a revision that resolves to a commit |
| `ADAPTIVE_EXTENSION_INVALID` | finding, exit `1` | `extensions check`: an item of the **Extension validation** rule of `CAP-DLV-adaptive-kernel`, such as a missing referenced document (a missing `bundle:` check file included); `show` and `plan` refuse on it | Correct the named entry in the bundle's `adaptive/extension.toml` or in `[tool.devkit-adaptive]`, then rerun `extensions check` |
| `ADAPTIVE_EXTENSION_CONFLICT` | finding, exit `1` | Two entries, in one source or two, define one role ID (a kernel role ID included), one gate name, one check ID in a tier or gate, or one route condition | Rename the project entry, or `disable` the bundle entry and add the project's own |
| `ADAPTIVE_COMMAND_UNRESOLVED` | finding, exit `1` | `extensions check --resolve-commands`: a check's `argv[0]` does not resolve: a bare name not on `PATH`, or a path containing `/` that is no executable file (a mapped `bundle:` `argv[0]` needs only to exist; a missing one is `ADAPTIVE_EXTENSION_INVALID`) | Install the command or put it on `PATH`, make the script executable, or disable the check |
| `ADAPTIVE_PROJECT_CHECK_MISSING` | warning | `plan --tier batch` finds no batch check sourced from the project | Declare the project's complete verification as a `[[tool.devkit-adaptive.checks.batch]]` entry |
| `ADAPTIVE_BOUNDARY_EXISTS` | error, exit `1` | `boundary snapshot` of a recorded task without `--replace` | Pass `--replace`, or choose another task ID |
| `ADAPTIVE_BOUNDARY_UNKNOWN` | error, exit `1` | `boundary audit`, `boundary clear` or `plan --task` names an unrecorded task | Run `boundary list` for the recorded IDs, or record the task with `boundary snapshot` |
| `ADAPTIVE_BOUNDARY_RECORD_INVALID` | warning; error, exit `1` for the named task's own record in `boundary audit` and `plan --task` | A boundary record cannot be parsed; the command continues with the others, `boundary clear` removes it with the warning, and `boundary snapshot --replace` replaces it from its arguments with the warning that no field was kept | Record the task again with `boundary snapshot --replace`, or remove it with `boundary clear` |
| `ADAPTIVE_SCOPE_OVERLAP` | finding, exit `1` | `boundary check`: two scopes recorded in one worktree overlap | Run the tasks in sequence, or narrow one scope or change its worktree with `boundary snapshot --replace` |
| `ADAPTIVE_BOUNDARY_VIOLATION` | finding, exit `1`; warning from `plan --task` | `boundary audit` found at least one finding; `plan --task` found a HEAD that does not descend from the recorded HEAD, so committed paths are not included | Return the task for a bounded repair that reverts the named change, or record a wider scope first; leave a change another task of the worktree made in place; for the `plan` warning, run `boundary audit --task <id>` |
| `ADAPTIVE_CONTEXT_INVALID` | finding, exit `1` | `context check`: the record, a kernel or extension heading, or the `Source:` line is missing, or the `Source:` value is not a hexadecimal commit ID | Restore the headings and `Source:` line from the adaptive-dev current-context template; for a non-hexadecimal `Source:` value, record the commit the fix and the JSON `commit` field name |
| `ADAPTIVE_CONTEXT_STALE` | warning | `context check`: a commit after `Source` changed a path other than the record, or the hexadecimal `Source` resolves to no commit or is not an ancestor of HEAD | Update the current context and record the landed commit the fix names on its `Source:` line |

Codes of other packages pass through unchanged, among them `ARGUMENT_INVALID` and `GIT_FAILED`.

## Library

`devkit_adaptive.features.extensions.usecases.resolve.ResolveExtensionsUseCase().execute(root, bundle=None)` returns
the merged `Extensions`, or raises `ExtensionsRefused` whose `findings` hold every invalid item and conflict; it never
resolves commands. Only `devkit_adaptive.features.extensions.usecases.check.CheckExtensionsUseCase().execute(root,
bundle=None, resolve_commands=False)` reports `ADAPTIVE_COMMAND_UNRESOLVED`, when `resolve_commands` is true, in the
findings of its returned `Resolution`.
