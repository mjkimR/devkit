---
id: CAP-DLV-adaptive-kernel
title: Adaptive kernel commands and extension contract
summary: "The devkit adaptive extensions, plan, boundary and context commands resolve domain extensions, list tier checks and document targets, record and audit task boundaries, and check the current-context record; they dispatch no agent and run no check."
area: delivery
status: planned
usecases:
  - UC-extend-adaptive-development
entrypoints:
  - packages/devkit-adaptive/src/devkit_adaptive/features/extensions/
  - packages/devkit-adaptive/src/devkit_adaptive/features/plan/
  - packages/devkit-adaptive/src/devkit_adaptive/features/boundary/
  - packages/devkit-adaptive/src/devkit_adaptive/features/context/
---

# [CAP-DLV-adaptive-kernel] Adaptive kernel commands and extension contract

## 1. Summary

The four `devkit adaptive` command groups give the `/adaptive-dev` coordinator mechanical facts it would otherwise
judge by hand: `extensions` resolves what domain bundles and the project add to the kernel, `plan` lists the checks,
roles and document targets of one verification tier, `boundary` records each delegated task's dispatch boundary and
audits its return, and `context` checks the structure and freshness of `.devkit/adaptive-dev.md`. The coordinator
still dispatches every role, runs every check and decides every landing (`CAP-DLV-adaptive-development`).

A domain bundle extends the kernel through one declared extension file, never by editing kernel assets. This
capability owns the behavior of that contract; DESIGN-adaptive-extension-schema owns the extension, record and plan
file formats. `ADR-adaptive-kernel-recast` owns the kernel and the ledger-free boundary group,
`ADR-adaptive-extension-points` owns the extension file and its merge, and `ADR-adaptive-check-tiers` owns the task,
batch, gate and landing tiers whose inputs `plan` lists. Installation without devkit-spec stays
`CAP-DLV-adaptive-development#independent-installation`.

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
   `.devkit/config.toml`, merge them by bundle name, file order and then project configuration, drop the entries the
   project's `disable` list names, and print the result.
2. **Extension conflicts**: IF two sources define the same role ID, the same check ID in one tier or gate, or the same
   route condition, THEN `extensions show`, `extensions check` and `plan` MUST fail with `ADAPTIVE_EXTENSION_CONFLICT`
   naming both sources and print no merged result.
3. **Extension validation**: `devkit adaptive extensions check` MUST report in one run every unknown schema version,
   missing referenced document, unknown role base or `extends` target, task-tier entry that is not a command and
   `disable` ID naming no entry, each with `ADAPTIVE_EXTENSION_INVALID`; `extensions show` and `plan` MUST refuse an
   invalid extension with the same code.
4. **Command resolution**: WHERE `--resolve-commands` is given, `extensions check` MUST also report with
   `ADAPTIVE_COMMAND_UNRESOLVED` each check whose `argv[0]` does not resolve on the running machine and each
   `bundle:` element whose file does not exist.
5. **Unsynced bundle input**: WHERE `--bundle <source dir>` is given, `extensions show|check` and `plan` MUST read only
   that bundle source's extension, with no receipt, project configuration, other bundle or project required; extension
   paths are bundle-source relative in both modes and printed project-relative, as the given directory joined with
   the path under `--bundle`.
6. **Resolved plan**: `devkit adaptive plan --tier <tier>` MUST print, in extension merge order, the checks of that
   tier whose `paths` cover a given or changed path (an entry without `paths` always applies), the roles the tier
   names and, for `batch`, the document targets; the same inputs MUST give byte-identical output.
7. **Check inputs**: WHERE `plan` is given `--task <id>` or `--base <rev>`, it MUST write the changed-path list under
   the common Git directory, keyed by the task or the batch base, and print for each check the environment
   `DEVKIT_ADAPTIVE_BASE` and `DEVKIT_ADAPTIVE_CHANGED` (that file); with `--paths` it MUST write no file and set
   neither variable.
8. **Project check warning**: WHEN `plan --tier batch` finds no batch check sourced from project configuration, it MUST
   warn `ADAPTIVE_PROJECT_CHECK_MISSING`.
9. **Uncovered paths**: WHEN the batch plan is computed, the command MUST list each changed path that no current
   document of the selected namespace covers through `entrypoints` and no `docs.ignore` prefix covers, excluding
   indexed documents and `.devkit/adaptive-dev.md`.
10. **Boundary snapshot**: `devkit adaptive boundary snapshot` MUST record the task worktree, HEAD, scope, commit
    authority and the digests of paths dirty at assignment under the common Git directory by atomic replace, refuse a
    recorded task ID with `ADAPTIVE_BOUNDARY_EXISTS` unless `--replace` is given, and write no tracked file.
11. **Corrupt record**: IF a boundary record cannot be parsed, THEN every boundary command and `plan --task` MUST report
    `ADAPTIVE_BOUNDARY_RECORD_INVALID` naming the task and continue with the other records.
12. **Scope overlap**: `devkit adaptive boundary check` MUST report every pair of recorded task scopes that overlap
    with `ADAPTIVE_SCOPE_OVERLAP`.
13. **Boundary audit**: `devkit adaptive boundary audit --task <id>` MUST report, from the recorded snapshot, changed
    paths outside the scope, changed `boundary.hub_only` paths, commits without commit authority, changed
    dirty-at-assignment files and a HEAD that does not descend from the recorded HEAD, and exit `1` with
    `ADAPTIVE_BOUNDARY_VIOLATION` when any is found.
14. **Boundary listing**: `devkit adaptive boundary list` MUST print each recorded task with its scope, worktree, HEAD
    and dirty state and make no agent liveness claim; `boundary clear --task <id>` removes exactly that record.
15. **Literal scope**: Scope comparison MUST use normalized literal prefixes on whole path segments, with `.` covering
    the worktree: `src/a` covers `src/a/b` and not `src/ab`.
16. **Context check**: `devkit adaptive context check` MUST fail with `ADAPTIVE_CONTEXT_INVALID` on a missing record,
    a missing kernel or extension heading or a missing `Source:` line, with a fix naming the template headings.
17. **Context staleness**: WHEN a commit in `Source..HEAD` changes a path other than the record, or `Source` is
    unresolvable or not an ancestor of HEAD, `context check` MUST report the warning `ADAPTIVE_CONTEXT_STALE` whose
    fix names the landed commit to record.
18. **Repository preservation**: The kernel commands MUST leave tracked files, the index and every worktree's status
    unchanged; their state lives only under the common Git directory.
19. **Approach independence**: The kernel commands MUST require no approach value; only extension discovery reads the
    bundle selection.

## 4. Interfaces and Limits

### Commands

The groups mount under `devkit adaptive`, the entry point `adaptive = "devkit_adaptive.cli:cli"` of
`devkit-adaptive` (`ARCH-05-3-command-plugins`). Every command takes `--format text|json` and the standard `-q`, `-v`,
`--strict` and `-w/--workspace-root` options, resolves the repository as the Git work tree containing the workspace
root and works from any worktree of it. Output follows `ARCH-08-1-agent-output`. Task IDs match
`^[a-z0-9][a-z0-9-]{0,39}$`.

| Command | Flags | Output |
| --- | --- | --- |
| `devkit adaptive extensions show` | `[--bundle <dir>]` | The merged extension: kernel and extension roles, task and batch checks, gates, `hub_only`, `docs.ignore`, `entry.read`, routes and current-context headings; text lines `[ROLE: <id> source=… base=… file=…]`, `[CHECK: <id> tier=… source=… paths=…]`, `[GATE: …]`, `[ROUTE: …]`, `[HEADING: …]`, `[HUB_ONLY: …]`, `[DOCS_IGNORE: …]`, `[ENTRY_READ: …]` |
| `devkit adaptive extensions check` | `[--bundle <dir>] [--resolve-commands]` | Every validation finding of one run; exit `0` when none |
| `devkit adaptive plan` | `--tier task\|batch\|gate:<name>`, exactly one of `--paths <path>...`, `--base <rev>`, `--task <id>`; `[--bundle <dir>]` | Matching checks, each with its mapped `argv` and, outside `--paths`, its `env`; the tier's roles (`task`: none; `batch`: `reviewer` and `documenter` with their overlays; `gate:<name>`: the gate's roles); for `batch`, `documents` (each changed path with its owning documents) and `uncovered` |
| `devkit adaptive boundary snapshot` | `--task <id> --scope <prefix>... [--commit] [--worktree <path>] [--replace]` | The recorded snapshot |
| `devkit adaptive boundary check` | none | Each overlapping pair of recorded scopes |
| `devkit adaptive boundary audit` | `--task <id>` | Each finding with its kind: `outside-scope`, `hub-only`, `commit-not-granted`, `dirty-at-assign-changed`, `head-not-descendant` |
| `devkit adaptive boundary list` | none | Each recorded task with scope, worktree, HEAD and dirty state |
| `devkit adaptive boundary clear` | `--task <id>` | The removed task |
| `devkit adaptive context check` | `[--path <file>]` (default `.devkit/adaptive-dev.md`) | Structure findings and the staleness warning |

- `--base` takes the changed paths of `<rev>..HEAD` plus the uncommitted paths of the current worktree; `--task`
  takes the recorded HEAD as base and the audit's changed paths. A rename counts under both names.
- `--scope` entries are literal: a glob character, an empty entry or a path outside the worktree is
  `ARGUMENT_INVALID`, exit `2`.
- An undeclared gate name in `--tier gate:<name>` is `ARGUMENT_INVALID`, exit `2`.
- The extension fields, the `bundle:` argument mapping, the merge and conflict keys, the kernel role table, the check
  environment and the record and plan file formats are in DESIGN-adaptive-extension-schema.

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
| `ADAPTIVE_EXTENSION_CONFLICT` | finding, `1` | Two sources define one role ID, one check ID in a tier or gate, or one route condition |
| `ADAPTIVE_COMMAND_UNRESOLVED` | finding, `1` | `extensions check --resolve-commands`: `argv[0]` is not found, or a `bundle:` file is missing |
| `ADAPTIVE_PROJECT_CHECK_MISSING` | warning | `plan --tier batch` with no project-sourced batch check |
| `ADAPTIVE_BOUNDARY_EXISTS` | error, `1` | `boundary snapshot` of a recorded task without `--replace` |
| `ADAPTIVE_BOUNDARY_UNKNOWN` | error, `1` | `boundary audit`, `boundary clear` or `plan --task` names an unrecorded task |
| `ADAPTIVE_BOUNDARY_RECORD_INVALID` | warning | A boundary record cannot be parsed; the command continues with the others |
| `ADAPTIVE_SCOPE_OVERLAP` | finding, `1` | `boundary check`: two recorded scopes overlap |
| `ADAPTIVE_BOUNDARY_VIOLATION` | finding, `1` | `boundary audit` found at least one finding |
| `ADAPTIVE_CONTEXT_INVALID` | finding, `1` | `context check`: the record, a kernel or extension heading, or the `Source:` line is missing |
| `ADAPTIVE_CONTEXT_STALE` | warning | `context check`: work after `Source` changed paths other than the record, or `Source` is unresolvable or not an ancestor of HEAD |

Codes of other packages pass through unchanged, among them `ARGUMENT_INVALID` and `GIT_FAILED`.

### Stated limits

- Ignored files and writes outside the task worktree are not observed by `boundary audit`.
- A changed submodule counts as its one path.
- A selected bundle without an extension contributes nothing; a missing receipt without `--bundle` resolves only the
  project configuration; a missing `[tool.devkit-adaptive]` table is empty.
