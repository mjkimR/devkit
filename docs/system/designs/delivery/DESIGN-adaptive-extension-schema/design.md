---
id: DESIGN-adaptive-extension-schema
title: "Adaptive extension schema and kernel state files"
status: active
summary: "Datasheet of the schema 1 and 2 adaptive extension file, the project table, path mapping, merge keys, kernel roles, check environment and the boundary and plan files the kernel commands write; behavior stays with the kernel capability."
area: delivery
related_capabilities: [CAP-DLV-adaptive-kernel]
entrypoints:
  - packages/devkit-development/src/devkit_adaptive/features/extensions/
  - packages/devkit-development/src/devkit_adaptive/features/boundary/
  - packages/devkit-development/src/devkit_adaptive/features/plan/
  - packages/devkit-development/src/devkit_adaptive/utils/patterns.py
---

# [DESIGN-adaptive-extension-schema] Adaptive extension schema and kernel state files

A domain bundle author writes an extension file that devkit reads back, a project adds to it from its configuration,
and the kernel commands leave records that a later command, another worktree or a check script reads. Each of these
formats needs one statement that authors, the resolver and check scripts agree on. The behavior that reads them is
`CAP-DLV-adaptive-kernel`.

## Extension file, schemas 1 and 2

A bundle ships `adaptive/extension.toml` as an ordinary `document` asset (`CAP-DIST-manifest-spec`). It is UTF-8
TOML. The resolver reads it through the deployed asset path of the installation receipt, so a project override under
`.devkit/overrides/<bundle>/adaptive/extension.toml` replaces it in place.

| Key | Type | Meaning |
| --- | --- | --- |
| `schema` | integer, required | `1`, or `2` when `boundary.hub_only` holds a pattern; schema 2 is schema 1 plus those patterns, so a kernel that reads only schema 1 refuses the file by its version. A missing or other value is `ADAPTIVE_EXTENSION_INVALID` and stops reading the file |
| `roles` | array of tables | One entry per role; two shapes below |
| `roles[].id` | string, required | Matches `[a-z0-9][a-z0-9-]{0,39}`; unique across all sources and distinct from every kernel role ID |
| `roles[].subagent` | string | Domain role: a `subagent` asset ID the same bundle ships |
| `roles[].extends` | string | Overlay: one of `planner`, `implementer`, `reviewer`, `documenter`, `clarifier`, `lead` |
| `roles[].file` | string | Bundle-source-relative role file: required with `extends` (overlay), optional with `subagent` (domain role) |
| `roles[].description` | string, optional | Free text |
| `checks.task`, `checks.batch` | arrays of tables | Check entries of the task and batch tiers |
| `gates.<name>` | table | An on-demand gate named `<name>`; the name matches the role ID pattern and is unique across sources |
| `gates.<name>.description` | string, optional | Free text |
| `gates.<name>.roles` | array of strings | Role IDs from any source, the kernel included; an ID naming no role is `ADAPTIVE_EXTENSION_INVALID` |
| `gates.<name>.checks` | array of tables | Check entries of the gate |
| `boundary.hub_only` | array of strings | Project-relative entries only the Host edits: a literal path prefix, or, under schema 2, a pattern when it holds `*`, `?` or `[` (see "Path patterns"); a pattern under schema 1 is `ADAPTIVE_EXTENSION_INVALID` |
| `docs.ignore` | array of strings | Literal path prefixes never reported as uncovered; no glob character |
| `entry.read` | array of strings | Bundle-source-relative documents the entry reads at start |
| `entry.routes` | array of tables | `{when, read}` or `{when, skill}`; `when` is unique across sources, compared case-folded with whitespace collapsed |
| `current_context.headings` | array of strings | H2 headings appended after the kernel headings |

A role entry has either `subagent` (a domain role) or `extends` with `file` (an overlay), never both. A domain role's
`subagent` names a `subagent` asset of the same bundle, and its optional `file` is the role file the Host names to that
subagent. An overlay or domain role file is a bundle role file (`CAP-DIST-agent-projections#bundle-role-files`). A key the schema does not list is `ADAPTIVE_EXTENSION_INVALID`.

A check entry has exactly the keys `id`, `argv`, `paths` and `timeout`:

| Key | Type | Meaning |
| --- | --- | --- |
| `id` | string, required | Unique within its tier or gate |
| `argv` | array of strings, required | The command; never a shell string |
| `paths` | array of strings, optional | Literal whole-segment prefixes; omitted means the check always applies |
| `timeout` | integer seconds, optional | Default `600` |

### Path patterns

An entry of `boundary.hub_only` or of `boundary snapshot --scope` that holds `*`, `?` or `[` is a pattern in the
dialect of the rule settings override `path` of `devkit rules`; any other entry is a literal whole-segment prefix.

| Element | Meaning |
| --- | --- |
| Separator | `/`; the pattern is relative to the project or worktree root and one trailing `/` is dropped |
| `**` | A whole segment matching zero or more path segments; `**` inside a segment is invalid |
| `*`, `?`, `[...]`, `[!...]` | Within one segment, as `fnmatch.fnmatchcase`: case-sensitive, a leading `.` not special |
| Coverage | A pattern covers a path it matches and every path below a directory it matches |
| Invalid | Empty, a leading `/`, a `\` or `:`, an empty, `.` or `..` segment, `**` inside a segment, an unclosed `[`: `ARGUMENT_INVALID` for `--scope`, `ADAPTIVE_EXTENSION_INVALID` at `boundary.hub_only[<i>]` |

`docs/decisions/materials/*/status.md` covers `docs/decisions/materials/m1/status.md` and not `docs/decisions/materials/m1/notes.md`;
`docs/**/status.md` covers `docs/status.md` and `docs/a/b/status.md`.

### Project table

`[tool.devkit-adaptive]` in `.devkit/config.toml` takes the same keys without `schema`, patterns in `boundary.hub_only` included. Its roles carry no `subagent`:
each one `extends` a kernel role with a project-relative `file`. Every path in it is project-relative, and a `bundle:`
element is invalid there. It adds one key:

| Key | Type | Meaning |
| --- | --- | --- |
| `disable` | array of strings | Role, check or gate IDs removed after the merge; an ID naming no entry, or naming a kernel role, is `ADAPTIVE_EXTENSION_INVALID` |

`disable` removes every role, check and gate with a listed ID: a check ID from every tier and gate that holds it, and
a role ID also from every gate's `roles`. The six kernel roles are never removed.

devkit-dist passes `[tool.*]` tables through unread, so the table needs no distribution change.

## Paths and the `bundle:` mapping

Every path inside an extension file (role files, `entry.read`, route documents, check scripts) is relative to the
bundle source root. The resolver maps it and prints the result project-relative:

| Mode | A bundle-relative path `<rel>` becomes |
| --- | --- |
| Receipt (default) | The deployed path of the bundle asset that contains `<rel>`: `.devkit/managed/<bundle>/<rel>`, or `.devkit/overrides/<bundle>/<rel>` when an override exists |
| `--bundle <dir>` | `<dir>/<rel>`, joined with the directory as given; only `<dir>/bundle.toml` and `<dir>/adaptive/extension.toml` are read |

In a check's `argv`, an element that starts with `bundle:` is such a path: `bundle:scripts/engine_lint.py` becomes
`.devkit/managed/<bundle>/scripts/engine_lint.py` in receipt mode. Every other element passes unchanged.

## Merge order and conflict keys

The resolver starts from the six kernel roles, orders sources by bundle name, keeps each file's entry order, and
appends the project table last. It then validates gate roles and `disable` and applies `disable`. Two entries sharing
one of these keys, in one source or in two, is `ADAPTIVE_EXTENSION_CONFLICT` naming both sources, and no merged result
is printed:

| Entry | Conflict key |
| --- | --- |
| Role | `id`, across every source and the kernel role IDs `planner`, `implementer`, `reviewer`, `documenter`, `clarifier` and `lead` |
| Gate | `<name>`, across every source |
| Check | `id` within `checks.task`, within `checks.batch` or within one gate's `checks` |
| Route | `when`, case-folded with whitespace collapsed |

`boundary.hub_only`, `docs.ignore`, `entry.read` and `current_context.headings` never conflict: a value repeated
across sources is kept once, at its first position. The `source` of an entry is `kernel` for a kernel role, the bundle
name, or `project` for the project table. `plan` lists checks in this merge order.

## Kernel roles

The kernel roles are a code constant, never read from a file. Each role file is a bundle role file of the
`development` bundle, deployed at `.devkit/managed/development/adaptive/roles/<id>.md`. The resolver prefers the corresponding override. The workflow engine reads only direct children of `roles/`, so the two implementers remain distinct. Each base subagent is a generic
subagent of the `essential` bundle (`CAP-DIST-essential-bundle`).

| Role ID | Base subagent | Role file |
| --- | --- | --- |
| `planner` | `role-worker` | `adaptive/roles/planner.md` |
| `implementer` | `implementer` | `adaptive/roles/implementer.md` |
| `reviewer` | `reviewer` | `adaptive/roles/reviewer.md` |
| `documenter` | `implementer` | `adaptive/roles/documenter.md` |
| `clarifier` | `role-worker` | `adaptive/roles/clarifier.md` |
| `lead` | `role-worker` | `adaptive/roles/lead.md` |

## Check environment

Outside `--paths` mode, `plan` prints for each check the environment the Host sets when it runs the command:

| Variable | Value |
| --- | --- |
| `DEVKIT_ADAPTIVE_BASE` | Full commit ID of the base: the recorded HEAD for `--task`, the resolved `--base` revision otherwise |
| `DEVKIT_ADAPTIVE_CHANGED` | Absolute path of the plan changed-path file below |

A check limits itself to touched files, or to lines added since the base, from these two values.

## Plan changed-path file

| Property | Value |
| --- | --- |
| Location | `<git-common-dir>/devkit-adaptive/plan/<key>.changed`, where `<git-common-dir>` is `git rev-parse --path-format=absolute --git-common-dir` |
| Key | The task ID for `--task`; `batch-<full base commit ID>` for `--base` |
| Encoding | UTF-8, one workspace-relative POSIX path per line, newline-terminated, sorted, no duplicates |
| Content (`--base`) | Committed paths of base..HEAD without rename detection (both names of a rename) plus uncommitted and untracked paths (`CAP-DLV-adaptive-kernel#check-inputs`) |
| Content (`--task`) | The changed paths of the boundary audit (`CAP-DLV-adaptive-kernel#boundary-audit`): uncommitted and untracked paths except a path dirty at assignment and unchanged since; a dirty-at-assignment path whose content changed, even when it is clean now; committed paths of recorded HEAD..HEAD only when HEAD descends from the recorded HEAD (`CAP-DLV-adaptive-kernel#check-inputs`); paths left to another recorded task of the worktree are omitted (`CAP-DLV-adaptive-kernel#shared-worktree-attribution`) |
| Lifetime | Rewritten by each `plan` run with the same key; never tracked |

```text
scenes/level1.tscn
src/engine/physics.gd
```

## Boundary record

| Property | Value |
| --- | --- |
| Location | `<git-common-dir>/devkit-adaptive/boundary/<task>.json`, shared by every worktree of the repository |
| Identity | The task ID; one record per task |
| Encoding | JSON object in ASCII (non-ASCII characters as `\u` escapes, a path that is not valid UTF-8 as its surrogate-escaped form, read back unchanged), written to a temporary file in the same directory and moved into place with `os.replace` |
| Lifetime | Written by `boundary snapshot`, replaced by `snapshot --replace` (which keeps `worktree`, `scope` and `commit` unless restated, always keeps `dirty_at_assign` and writes a new `head` and `recorded_at`), removed by `boundary clear`; never tracked |

| Field | Type | Meaning |
| --- | --- | --- |
| `schema` | integer | `1` when every `scope` entry is a literal prefix; `2` when at least one is a pattern, so an earlier reader refuses the record instead of reading a pattern as a literal path |
| `task` | string | The task ID |
| `worktree` | string | Absolute path of the task worktree |
| `head` | string | Full commit ID of the worktree HEAD at snapshot |
| `scope` | array of strings | Literal prefixes relative to the worktree root, normalized lexically without resolving symbolic links (`.` covers the worktree), or patterns as written without a trailing `/` |
| `commit` | boolean | Whether the task may commit |
| `dirty_at_assign` | object | Each uncommitted or untracked path at the first snapshot (a replace keeps it, also when `--worktree` names another worktree) mapped to the SHA-256 hex digest of its content (a symbolic link's target text), or `null` when it is no regular file or link, such as a deleted path |
| `recorded_at` | string | UTC ISO 8601 timestamp with seconds and a `Z` suffix |

```json
{"schema": 1, "task": "engine-physics", "worktree": "/work/game-wt-physics",
 "head": "1111111111111111111111111111111111111111", "scope": ["src/engine"], "commit": true,
 "dirty_at_assign": {"notes.txt": "9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08"},
 "recorded_at": "2026-12-10T09:00:00Z"}
```

A record that is not this object, or whose `schema` does not match its `scope` entries, is reported as
`ADAPTIVE_BOUNDARY_RECORD_INVALID` and skipped.

## Example extension

An illustrative game-domain bundle declares a domain critic, an overlay of the kernel implementer, task and batch
checks, a playtest gate and its document inputs:

```toml
schema = 1

[[roles]]
id = "play-critic"
subagent = "play-critic"

[[roles]]
id = "engine-implementer"
extends = "implementer"
file = "roles/engine-implementer.md"

[[checks.task]]
id = "engine-lint"
argv = ["python3", "bundle:scripts/engine_lint.py"]
paths = ["src/", "scenes/"]
timeout = 120

[[checks.batch]]
id = "headless-smoke"
argv = ["python3", "bundle:scripts/smoke.py"]

[gates.playtest]
roles = ["play-critic"]

[[gates.playtest.checks]]
id = "probe"
argv = ["python3", "bundle:scripts/probe.py"]

[boundary]
hub_only = ["project.godot", "uv.lock"]

[docs]
ignore = ["assets/"]

[entry]
read = ["references/phases.md"]

[[entry.routes]]
when = "observation work"
read = "references/play-evidence.md"

[current_context]
headings = ["Play evidence index"]
```

A project that selects the bundle and adds its own complete verification, while turning the critic off:

```toml
[tool.devkit-adaptive]
disable = ["play-critic"]

[[tool.devkit-adaptive.checks.batch]]
id = "project-tests"
argv = ["just", "test"]
```

`extensions show` then lists no play-critic role and the playtest gate with no role, and `plan --tier batch` lists
`headless-smoke` before `project-tests`. Listing `implementer` in `disable` instead is `ADAPTIVE_EXTENSION_INVALID`,
and a project overlay with `id = "engine-implementer"` or `id = "reviewer"` is `ADAPTIVE_EXTENSION_CONFLICT`.

## Authority boundary

This design states formats only. The behavior that reads and writes them is owned by `CAP-DLV-adaptive-kernel`:
`CAP-DLV-adaptive-kernel#extension-discovery`, `CAP-DLV-adaptive-kernel#extension-conflicts`,
`CAP-DLV-adaptive-kernel#extension-validation`, `CAP-DLV-adaptive-kernel#command-resolution`,
`CAP-DLV-adaptive-kernel#unsynced-bundle-input`, `CAP-DLV-adaptive-kernel#check-inputs`,
`CAP-DLV-adaptive-kernel#boundary-snapshot`, `CAP-DLV-adaptive-kernel#corrupt-record`,
`CAP-DLV-adaptive-kernel#literal-scope` and `CAP-DLV-adaptive-kernel#glob-scope`. `ADR-adaptive-extension-points` owns the extension points and the merge
decision; `ADR-adaptive-kernel-recast` owns the ledger-free boundary records. Bundle role files are
`CAP-DIST-agent-projections#bundle-role-files`; the `document` asset kind is `CAP-DIST-manifest-spec`; the base
subagents' source bundle is `CAP-DIST-essential-bundle`.

## Update triggers

- A key, type or default of the extension file, the project table or a check entry, or a new schema version.
- The kernel role constant of `devkit_adaptive.features.extensions` or a role file path of the `development` bundle.
- The merge order, conflict keys or `disable` handling of `ResolveExtensionsUseCase`.
- The codes `ADAPTIVE_EXTENSION_INVALID` and `ADAPTIVE_EXTENSION_CONFLICT` of `devkit_adaptive.base.errors`.
- The variables `DEVKIT_ADAPTIVE_BASE` and `DEVKIT_ADAPTIVE_CHANGED`, the plan key or the changed-path file layout.
- A field of the boundary record or its location.

Recheck the examples with `devkit adaptive extensions check --bundle <fixture bundle dir>` and
`devkit adaptive plan --bundle <fixture bundle dir> --tier batch --paths src/engine/physics.gd --format json`.
