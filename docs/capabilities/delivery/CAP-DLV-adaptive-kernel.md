---
id: CAP-DLV-adaptive-kernel
title: Adaptive kernel commands and extension contract
summary: "The devkit adaptive extensions, plan, boundary and context commands resolve domain extensions, list tier checks and document targets, record and audit task boundaries, and check the current-context record; they dispatch no agent and run no check."
area: delivery
status: active
usecases:
  - UC-extend-adaptive-development
entrypoints:
  - packages/devkit-development/src/devkit_adaptive/features/extensions/
  - packages/devkit-development/src/devkit_adaptive/features/plan/
  - packages/devkit-development/src/devkit_adaptive/features/boundary/
  - packages/devkit-development/src/devkit_adaptive/features/context/
  - packages/devkit-development/src/devkit_adaptive/utils/
---

# [CAP-DLV-adaptive-kernel] Adaptive kernel commands and extension contract

## 1. Summary

The four `devkit adaptive` command groups give the `/adaptive-dev` coordinator mechanical facts it would otherwise
judge by hand: `extensions` resolves what domain bundles and the project add to the kernel, `plan` lists the checks,
roles and document targets of one verification tier, `boundary` records each delegated task's dispatch boundary and
audits its return, and `context` checks the structure and freshness of `.devkit/adaptive-dev.md`. The Host
decides which of them it uses (`CAP-DLV-adaptive-development#host-discretion`).

A domain bundle extends the kernel through one declared extension file, never by editing kernel assets. This
capability owns the behavior of that contract; `DESIGN-adaptive-extension-schema` owns the extension, record and plan
file formats. `ADR-adaptive-kernel-recast` owns the kernel and the ledger-free boundary group,
`ADR-adaptive-extension-points` owns the extension file and its merge, and `ADR-adaptive-host-discretion` owns the
optional use of `boundary` and `plan` and the tier names. Paired installation follows
`CAP-DLV-adaptive-development#independent-installation`.

Kernel role files resolve below `.devkit/managed/development/adaptive/roles/` with local overrides first. SDD workflow roles occupy the sibling `roles/` directory (`DESIGN-adaptive-extension-schema`).

## 2. Scope and Boundary

- **In-Scope**: resolving and validating extensions from selected bundles, an unsynced bundle source and project
  configuration; resolving the checks, roles and document targets of a tier and the changed-path input of its checks;
  recording, overlap-checking, auditing, listing and clearing per-task boundary snapshots; checking the
  current-context record's headings, `Source:` line and staleness.
- **Out-of-Scope**: dispatching roles, running checks, landing and the tier order (`CAP-DLV-adaptive-development`);
  the entrypoint-owner lookup behind document targets (`CAP-DOCS-document-lookup`); asset kinds, deployment and
  overrides of the extension file (`CAP-DIST-manifest-spec`, `CAP-DIST-agent-projections`); advisory output shape
  (`CAP-ADV-agent-advisory-protocol`).
- **Scope Excluded**: an assignment ledger, event history, lock, close state or governing-document validation
  (`ADR-adaptive-kernel-recast`); agent liveness; worktree creation or removal; writing the current-context record;
  a path-to-document mapping or evidence-tool list in the extension (frontmatter `entrypoints` stay the only owner of
  path-to-document facts, `ADR-adaptive-extension-points`).

## 3. Business Rules

1. **Extension discovery**: `devkit adaptive extensions show` MUST read each selected bundle's `adaptive/extension.toml`
   through the installation receipt's deployed asset path (an override first), then `[tool.devkit-adaptive]` of
   `.devkit/config.toml`, merge them after the six kernel roles by bundle name, file order and then project
   configuration, drop the roles, checks and gates the project's `disable` list names (a disabled role also leaves
   every gate's role list) and print the result.
2. **Extension conflicts**: IF two entries, in one source or two, define the same role ID (a kernel role ID such as
   `implementer` included), the same gate name, the same check ID in one tier or gate, or the same route condition,
   THEN `extensions show`, `extensions check` and `plan` MUST fail with `ADAPTIVE_EXTENSION_CONFLICT` naming both
   sources and print no merged result.
3. **Extension validation**: `devkit adaptive extensions check` MUST report in one run every unknown or missing schema
   version, unknown key, malformed ID, missing referenced document (a `bundle:` check element included), domain role
   `subagent` its bundle does not ship, unknown `extends` target, check entry without a command `argv`, gate role
   naming no role, `disable` ID naming no entry or naming a kernel role, malformed `boundary.hub_only` pattern and
   `boundary.hub_only` pattern under `schema = 1`, each with `ADAPTIVE_EXTENSION_INVALID`;
   `extensions show` and `plan` MUST refuse an invalid extension with the same code.
4. **Command resolution**: WHERE `--resolve-commands` is given, `extensions check` MUST also report with
   `ADAPTIVE_COMMAND_UNRESOLVED` each check whose `argv[0]` does not resolve on the running machine: a bare name not
   on `PATH` or a path containing `/` that is no executable file. Only `argv[0]` is resolved; a mapped `bundle:`
   `argv[0]` resolves when its file exists and need not be executable. A `bundle:` element of any `argv` position that
   maps to no existing file is `ADAPTIVE_EXTENSION_INVALID` (**Extension validation**) with or without the flag.
5. **Unsynced bundle input**: WHERE `--bundle <source dir>` is given, `extensions show|check`, `plan` and
   `context check` MUST read only that bundle source's `bundle.toml` and extension, with no receipt, project
   configuration or other bundle, and `extensions show|check` and `plan --paths` without `-w` MUST need no project;
   extension paths are bundle-source relative in both modes and are printed project-relative, or under `--bundle` as
   the given directory joined with the path.
6. **Resolved plan**: `devkit adaptive plan --tier <tier>` MUST print, in extension merge order, the checks of that
   tier whose `paths` cover a given or changed path (an entry without `paths` always applies), the roles the tier
   names and, for `batch`, the document targets; the same inputs MUST give byte-identical output.
7. **Check inputs**: WHERE `plan` is given `--task <id>` or `--base <rev>`, it MUST write the changed-path list under
   the common Git directory, keyed by the task or the batch base, and print for each check the environment
   `DEVKIT_ADAPTIVE_BASE` and `DEVKIT_ADAPTIVE_CHANGED` (that file); with `--paths` it MUST write no file and set
   neither variable. WHEN `--task` finds a HEAD that does not descend from the recorded HEAD, `plan` MUST warn
   `ADAPTIVE_BOUNDARY_VIOLATION` that committed paths are not included, name `boundary audit` in the fix and exit `0`.
8. **Project check warning**: WHEN `plan --tier batch` finds no batch check sourced from project configuration, it MUST
   warn `ADAPTIVE_PROJECT_CHECK_MISSING`.
9. **Uncovered paths**: WHEN the batch plan is computed, the command MUST list each changed path that no current
   document of the selected namespace covers through `entrypoints` and no `docs.ignore` prefix covers, excluding
   documents (an indexed document, or a deleted file that the index would have read,
   `CAP-DOCS-document-model#index-exclusions`, which is never a document target either) and `.devkit/adaptive-dev.md`.
10. **Boundary snapshot**: `devkit adaptive boundary snapshot` MUST record the task worktree, HEAD, scope, commit
    authority and the digests of paths dirty at assignment under the common Git directory by atomic replace, refuse a
    recorded task ID with `ADAPTIVE_BOUNDARY_EXISTS` unless `--replace` is given, and write no tracked file.
11. **Corrupt record**: IF a boundary record cannot be parsed, THEN `boundary check`, `boundary list`,
    `boundary audit` and `plan --task` MUST warn `ADAPTIVE_BOUNDARY_RECORD_INVALID` naming its task and continue with
    the other records; when it is the record of the task `audit` or `plan --task` names, the command fails with the
    same code and exit `1`, and `boundary clear` removes it with the warning.
12. **Scope overlap**: `devkit adaptive boundary check` MUST report every pair of tasks recorded in one worktree whose
    scopes overlap with `ADAPTIVE_SCOPE_OVERLAP`; the same scope in two worktrees is no overlap.
13. **Boundary audit**: `devkit adaptive boundary audit --task <id>` MUST report, from the recorded snapshot, changed
    paths outside the scope, changed `boundary.hub_only` paths, commits without commit authority, changed
    dirty-at-assignment files and a HEAD that does not descend from the recorded HEAD, and exit `1` with
    `ADAPTIVE_BOUNDARY_VIOLATION` when any is found.
14. **Boundary listing**: `devkit adaptive boundary list` MUST print each recorded task with its scope, worktree, HEAD
    and dirty state and make no agent liveness claim; `boundary clear --task <id>` removes exactly that record.
15. **Literal scope**: Scope and `boundary.hub_only` comparison MUST treat an entry without a glob character (`*`, `?`
    or `[`) as a literal prefix on whole path segments, normalized lexically against the worktree root without
    resolving symbolic links, with `.` covering the worktree: `src/a` covers `src/a/b` and not `src/ab`.
16. **Context check**: `devkit adaptive context check` MUST fail with `ADAPTIVE_CONTEXT_INVALID` on a missing record,
    a missing H1 title, a missing `Source:` line as the first non-blank line after the title, a `Source:` value that
    is not a hexadecimal commit ID (at least 7 digits, abbreviated or full, so `HEAD` or a branch name is invalid) or a missing kernel or
    extension H2 heading, with a fix naming the template headings, or for a non-hexadecimal `Source:` value the
    commit to record.
17. **Context staleness**: WHEN a commit in `Source..HEAD` changes a path other than the record, or the hexadecimal
    `Source` resolves to no commit or is not an ancestor of HEAD, `context check` MUST report the warning `ADAPTIVE_CONTEXT_STALE` whose
    fix names the landed commit to record.
18. **Repository preservation**: The kernel commands MUST leave tracked files, the index and every worktree's status
    unchanged; their state lives only under the common Git directory. Besides that state, `plan --tier batch` MAY
    refresh the ignored devkit-docs parse cache `.devkit/transient/docs/document-index.json`, as any document lookup
    does.
19. **Approach independence**: The kernel commands MUST require no approach value; only extension discovery reads the
    bundle selection.
20. **Glob scope**: The kernel commands MUST treat a `--scope` or `boundary.hub_only` entry with a glob character as a
    pattern of the rule settings override `path` dialect of `devkit rules`: worktree-relative, matched segment by
    segment and case-sensitively, `*`, `?` and `[...]` within one segment, and `**`, only as a whole segment, for zero
    or more segments. A pattern covers a changed path when it matches the path or one of its ancestor directories;
    `boundary audit` reports with it, and `boundary check` reports two entries as overlapping exactly when some path
    is covered by both.
21. **Boundary replace**: WHEN `boundary snapshot --replace` finds a readable record of the task, it MUST keep each of
    the recorded worktree, scope and commit authority the call does not restate (`--worktree`, `--scope`,
    `--commit` or `--no-commit`) and the recorded dirty-at-assignment digests, and record the HEAD of the resulting
    worktree and a new timestamp; `--scope` is required only when no record is kept.
22. **Corrupt record replace**: IF `boundary snapshot --replace` finds a record of the task that cannot be parsed, THEN
    it MUST write the record from the arguments alone and warn `ADAPTIVE_BOUNDARY_RECORD_INVALID` that no field was
    kept.
23. **Shared worktree attribution**: WHERE another recorded task names the same worktree, `boundary audit` and
    `plan --task` MUST leave out each changed path that only the other task's scope covers and that changed since that
    task's own snapshot, and `boundary audit` MUST list those paths under that task. A path changed before the other
    task was recorded, or covered by no scope, stays a finding. Tests:
    `packages/devkit-development/tests/integration/features/boundary/test_audit.py` and
    `packages/devkit-development/tests/integration/features/plan/test_task_plan.py`.

## 4. Interfaces and Limits

### Commands

The groups mount under `devkit adaptive`, the entry point `adaptive = "devkit_adaptive.cli:cli"` of
`devkit-development` (`ARCH-05-3-command-plugins`). Every command takes `--format text|json` and the standard `-q`, `-v`,
`--strict` and `-w/--workspace-root` options, resolves the repository as the Git work tree containing the workspace
root and works from any worktree of it. Output follows `ARCH-08-1-agent-output`. Task IDs match
`^[a-z0-9][a-z0-9-]{0,39}$`.

| Command | Flags | Output |
| --- | --- | --- |
| `devkit adaptive extensions show` | `[--bundle <dir>]` | The merged extension: sources, kernel and extension roles, task and batch checks, gates, routes, `entry.read`, `hub_only`, `docs.ignore`, current-context headings and the disabled IDs; text lines `[SOURCE: <name> kind=… path=…]`, `[ROLE: <id> source=… base=… extends=… file=…]`, `[CHECK: <id> tier=… source=… paths=… timeout=… argv=…]`, `[GATE: <name> source=… roles=…]`, `[ROUTE: when=… read=…\|skill=… source=…]`, `[ENTRY_READ: …]`, `[HUB_ONLY: …]`, `[DOCS_IGNORE: …]`, `[HEADING: …]`, `[DISABLED: …]` |
| `devkit adaptive extensions check` | `[--bundle <dir>] [--resolve-commands]` | Every validation finding of one run and `[EXTENSIONS: result=pass\|fail sources=… findings=…]`; exit `0` when none |
| `devkit adaptive plan` | `--tier task\|batch\|gate:<name>`, exactly one of `--paths <path>` (repeatable), `--base <rev>`, `--task <id>`; `[--bundle <dir>]` | Matching checks, each with its mapped `argv` and, outside `--paths`, its `env`; the tier's roles (`task`: none; `batch`: `reviewer` and `documenter` with their overlays; `gate:<name>`: the gate's roles); for `batch`, `documents` (each changed path with its owning documents) and `uncovered` |
| `devkit adaptive boundary snapshot` | `--task <id> [--scope <entry>...] [--commit\|--no-commit] [--worktree <path>] [--replace]`; `--scope` unless `--replace` keeps a record | The recorded snapshot |
| `devkit adaptive boundary check` | none | Each overlapping pair of scopes recorded in one worktree |
| `devkit adaptive boundary audit` | `--task <id>` | Each finding with its kind: `outside-scope`, `hub-only`, `commit-not-granted`, `dirty-at-assign-changed`, `head-not-descendant`; each other task of the worktree with the paths left to it |
| `devkit adaptive boundary list` | none | Each recorded task with scope, worktree, HEAD and dirty state |
| `devkit adaptive boundary clear` | `--task <id>` | The removed task |
| `devkit adaptive context check` | `[--path <file>]` (default `.devkit/adaptive-dev.md`, relative to the worktree top level), `[--bundle <dir>]` | `[CONTEXT: path=… source=… result=pass\|fail stale=…]`, the structure findings and the staleness warning |

- `--base` takes the changed paths of `<rev>..HEAD` plus the uncommitted paths of the current worktree; `--task`
  takes the recorded HEAD as base and the audit's changed paths. A rename counts under both names.
- A `--scope` entry without a glob character is literal and normalized lexically, without resolving symbolic links;
  one with a glob character is a pattern kept as written without a trailing `/`. An empty entry, a literal path that
  escapes the worktree and a malformed pattern (a leading `/`, a `\` or `:`, an empty, `.` or `..` segment, `**`
  inside a segment or an unclosed `[`) are `ARGUMENT_INVALID`, exit `2`, naming the entry and the reason.
- A tier other than `task`, `batch` or `gate:<name>`, an undeclared gate name and a `plan` run without exactly one
  input are `ARGUMENT_INVALID`, exit `2`.
- `boundary audit` and `context check` report the findings of invalid or conflicting extensions as errors (exit `1`);
  `audit` then skips its `hub-only` comparison.
- The extension fields, the `bundle:` argument mapping, the merge and conflict keys, the kernel role table, the check
  environment and the record and plan file formats are in `DESIGN-adaptive-extension-schema`.

### Codes and exit codes

Exit `0`: success, warnings included. Exit `1`: a finding, or a warning under `--strict` (`exit_on_warnings` of
`devkit_dist.adapters.cli`). Exit `2`: the command could not run. Every code is an `AdvisoryError` subclass of the
package base error (`CAP-ADV-agent-advisory-protocol`).

| Code | Level, exit | Meaning |
| --- | --- | --- |
| `ADAPTIVE_REPOSITORY_UNSUPPORTED` | error, `2` | The workspace root is in no Git work tree |
| `ADAPTIVE_WORKTREE_UNAVAILABLE` | error, `2` | `--worktree` or a recorded worktree is not a present worktree of the repository |
| `ADAPTIVE_REVISION_UNRESOLVED` | error, `2` | `--base` does not resolve to a commit, or HEAD is unborn |
| `ADAPTIVE_EXTENSION_INVALID` | finding, `1` | An `extensions check` item (**Extension validation**); `show` and `plan` refuse an invalid extension |
| `ADAPTIVE_EXTENSION_CONFLICT` | finding, `1` | Two entries define one role ID (a kernel role ID included), one gate name, one check ID in a tier or gate, or one route condition |
| `ADAPTIVE_COMMAND_UNRESOLVED` | finding, `1` | `extensions check --resolve-commands`: a check's `argv[0]` does not resolve on the machine (bare name not on `PATH`, `/` path not executable; a mapped `bundle:` path only has to exist) |
| `ADAPTIVE_PROJECT_CHECK_MISSING` | warning | `plan --tier batch` with no project-sourced batch check |
| `ADAPTIVE_BOUNDARY_EXISTS` | error, `1` | `boundary snapshot` of a recorded task without `--replace` |
| `ADAPTIVE_BOUNDARY_UNKNOWN` | error, `1` | `boundary audit`, `boundary clear` or `plan --task` names an unrecorded task |
| `ADAPTIVE_BOUNDARY_RECORD_INVALID` | warning; error, `1` for the named task's own record in `boundary audit` and `plan --task` | A boundary record cannot be parsed; the command continues with the others, and `boundary snapshot --replace` replaces the task's own record from its arguments |
| `ADAPTIVE_SCOPE_OVERLAP` | finding, `1` | `boundary check`: two scopes recorded in one worktree overlap |
| `ADAPTIVE_BOUNDARY_VIOLATION` | finding, `1`; warning from `plan --task` | `boundary audit` found at least one finding; `plan --task` found a HEAD that does not descend from the recorded HEAD, so committed paths are not included |
| `ADAPTIVE_CONTEXT_INVALID` | finding, `1` | `context check`: the record, its H1 title, the `Source:` line or a kernel or extension heading is missing, or the `Source:` value is not a hexadecimal commit ID |
| `ADAPTIVE_CONTEXT_STALE` | warning | `context check`: work after `Source` changed paths other than the record, or the hexadecimal `Source` resolves to no commit or is not an ancestor of HEAD |

Codes of other packages pass through unchanged, among them `ARGUMENT_INVALID` and `GIT_FAILED`.

### Stated limits

- Ignored files and writes outside the task worktree are not observed by `boundary audit`.
- Git does not record who wrote a path, so `boundary audit` cannot tell when a task edits a path inside the scope of
  another recorded task of the same worktree, the record of a finished task included. A `snapshot --replace` renews the
  time the record compares, so an earlier edit that undid another task's path may move to that task.
- A changed submodule counts as its one path.
- A selected bundle without an extension contributes nothing; a missing receipt without `--bundle` resolves only the
  project configuration; a missing `[tool.devkit-adaptive]` table is empty.
- An extension whose `schema` is missing or not `1` or `2` reports that one item; its other entries are not read.
  A `boundary.hub_only` pattern needs `schema = 2` in a bundle extension (the project table has no `schema`); under
  `schema = 1` it is `ADAPTIVE_EXTENSION_INVALID`.
- `plan --bundle <dir> --paths` without `-w` reads no document index: a batch plan lists no owners and reports as
  uncovered every changed path no `docs.ignore` prefix covers.
