---
id: SPEC-cli-prune-dist
title: 'Prune devkit-dist CLI: maintenance history, shared, host status, list, recover'
summary: Remove the unused maintenance history and shared features with a deprecated pass-through for their config tables, drop host status, fold devkit list into status --bundles and recover into sync --recover.
status: in-progress
created: 2026-12-10
related_capabilities:
  - CAP-DLV-maintenance-history
  - CAP-COLL-shared-artifacts
  - CAP-DIST-sync-and-transactions
  - CAP-HOST-lifecycle-observation
  - CAP-WT-task-worktrees
  - CAP-VIEW-repository-viewer
related_usecases:
  - UC-record-a-maintenance-run
  - UC-find-the-latest-maintenance-run
workflow: sdd-spec-feature
---

# [SPEC-cli-prune-dist] Prune devkit-dist CLI: maintenance history, shared, host status, list, recover

## 1. Problem Statement & Motivation

The `devkit` command line carries surfaces the owner no longer uses or that duplicate another command:

- `devkit maintenance history {init,start,finish,publish,update,list,get}` (`devkit_agt.features.maintenance_history`)
  records maintenance runs on a history branch; no playbook or workflow calls it.
- `devkit shared {put,get,list,sweep}` (`devkit_dist.features.shared`) stores expiring shared artifacts; its only
  artifact kind, `proposal-review`, is produced only by its own test fixtures.
- `devkit host status` repeats the host hook report that `devkit status` already includes (`host_hooks`).
- `devkit list` and `devkit status` share one use-case module and answer two halves of one question.
- The hidden `devkit recover` is the only way to roll back an interrupted sync, yet it is a separate top-level
  command that `devkit sync` points to.

Each adds code, configuration, documentation and tests to maintain and widens the command set an agent must learn.

Agreed intent (user decisions, recorded in the Development payload):

1. Delete the maintenance history feature and its `devkit maintenance` command.
2. Delete the shared artifacts feature and its `devkit shared` command.
3. Keep accepting a leftover `[maintenance]` or `[shared]` table as a deprecated pass-through: never read, no
   error, a deprecation notice. Drop both from template generation and template lookup, and stop showing a default
   `shared.adapter`.
4. Remove `devkit host status` only; keep `devkit host hook`, the hook asset kind and all hook sync, receipt and
   manifest wiring.
5. Merge `devkit list` into `devkit status --bundles`.
6. Merge the hidden `devkit recover` into `devkit sync --recover`; recovery stays an explicit step, never automatic.
7. Keep the hook asset kind, dense and hybrid search, the viewer, adaptive-dev, override commands, the config
   template and `devkit bundle snapshot|refresh|validate|plan` unchanged.

## 2. User Stories

- **US-1**: As the owner, I want devkit to ship no maintenance history or shared artifact feature so that unused
  code, configuration and documentation stop costing maintenance.
- **US-2**: As a project with a leftover `[maintenance]` or `[shared]` table, I want every command to keep working
  and tell me the table is obsolete so that upgrading devkit never breaks my configuration.
- **US-3**: As an agent, I want one command per question (`devkit status` for installed state and hooks,
  `devkit status --bundles` for bundles, `devkit sync --recover` for rollback) so that guidance and hints name a
  single route.
- **US-4**: As a maintainer, I want the Living Spec to state the removals, with the reversed decisions recorded in a
  superseding ADR, so that later work does not rebuild against retired contracts.

## 3. Non-Goals

1. **Hooks stay**: `devkit host hook`, the `hook` asset kind, host hook sync, receipt and manifest wiring and the
   `InspectHost` use case behind `devkit status` are unchanged.
2. **No automatic recovery**: `devkit sync` never rolls back a pending journal on its own; a later edit still stops
   recovery with `RECOVERY_BLOCKED`.
3. **No configuration migration**: devkit does not rewrite or delete a leftover `[maintenance]` or `[shared]`
   table; the user removes it.
4. **No history cleanup**: an existing maintenance history branch or shared artifact store is left as is; nothing
   deletes it.
5. **History stays**: completed specs under `specs/`, `docs/materials/` and superseded ADR bodies keep their text.
6. **Sibling units' areas**: the `rules`, `workflow` and `isolated_execution` features, `devkit-docs`, the spec
   playbooks and the documents a sibling unit owns are not changed here; a needed edit there is reported.
7. **Kept surfaces**: dense and hybrid search, the viewer, adaptive-dev, override commands, the config template
   mechanism and `devkit bundle` subcommands are unchanged.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] The maintenance history feature is gone
- **Given** an installation of the changed packages
- **When** `devkit maintenance history list` runs
- **Then** it exits `2` with click's unknown-command usage error and no `HARNESS_COMMAND_UNAVAILABLE` stand-in;
  `devkit_agt.features.maintenance_history` does not exist; no installed package declares a `devkit.commands` or
  `devkit.config_tables` entry point named `maintenance`; and no source defines a `HISTORY_*` advisory code

### [AC-02] The shared artifacts feature is gone
- **Given** an installation of the changed packages
- **When** `devkit shared list` runs
- **Then** it exits `2` with click's unknown-command usage error; `devkit_dist.features.shared` does not exist; no
  source reads the `devkit.shared.adapters` entry-point group or `DEVKIT_SHARED_ADAPTER`; and no source defines a
  `SHARED_*` advisory code

### [AC-03] A leftover table is a deprecated pass-through
- **Given** `.devkit/config.toml` containing a `[maintenance]` table and a `[shared]` table with any contents
- **When** `devkit config show --format json`, `devkit status` and `devkit sync --check` run
- **Then** each keeps the exit code it has without the tables, none reports `CONFIG_INVALID`, each reports one
  `CONFIG_TABLE_DEPRECATED` notice per present table naming the table and `.devkit/config.toml`, and the effective
  configuration that `config show` prints has no `maintenance` or `shared` key; a `[shared]` table in
  `.devkit/config.local.toml` is accepted the same way with the notice naming that file

### [AC-04] Templates and the effective configuration drop both tables
- **Given** a project without either table
- **When** a selection command creates `.devkit/config.toml`, `devkit config template` runs and
  `devkit config show --format json` runs
- **Then** the written template and the template addition contain no `[shared]` or `[maintenance]` table and no
  `shared.adapter` key, no `devkit.config_tables` entry point is looked up for `maintenance`, and the effective
  configuration has no `shared` key and no `shared.adapter` source

### [AC-05] `devkit host status` is removed; hooks keep working
- **Given** a project whose receipt records host hooks
- **When** `devkit host status` runs, and `devkit status` and `devkit host hook` run
- **Then** `devkit host status` exits `2` with click's no-such-command usage error; `devkit status` still lists the
  hooks under `host_hooks` with their errors under `errors`; `devkit host hook` behaves as before (its existing
  tests pass); and every `[FIX]` that named `devkit host status` names `devkit status`

### [AC-06] `devkit status --bundles` replaces `devkit list`
- **Given** a devkit project
- **When** `devkit status --bundles` runs, and `devkit list` runs
- **Then** `devkit status --bundles` prints the JSON object the former `devkit list` printed (keys `installed`,
  `synchronized_assets`, `seeded`, `overrides`, `notices`) with its exit code (`0`; `1` under `--strict` when a
  package the project does not deploy fails to load); `devkit list` exits `2` with click's no-such-command usage
  error; and every `[FIX]` or hint that named `devkit list` names `devkit status --bundles`

### [AC-07] `devkit sync --recover` replaces `devkit recover`
- **Given** a project with a pending sync journal
- **When** `devkit sync --recover` runs, alone or with `--format json`
- **Then** it rolls back the journaled files exactly as the former `devkit recover` did, prints
  `[RECOVER: files=<n>]` (text) or `{"recovered_files": <n>}` (JSON) and exits `0`; without a journal it reports
  `files=0`; a file edited after the interrupted sync stops it with `RECOVERY_BLOCKED` and its former exit code,
  restoring nothing; combined with any other selection or mode flag it fails with `ARGUMENT_INVALID` (exit `2`);
  plain `devkit sync` with a pending journal still stops with `TRANSACTION_PENDING`, whose fix is
  `uv run devkit sync --recover`; the legacy-journal fix names `sync --recover`; and `devkit recover` exits `2`
  with click's no-such-command usage error

### [AC-08] Guidance and guides name only the remaining commands
- **Given** the changed bundle sources, guides and package READMEs
- **When** they are searched for `devkit list`, `devkit recover`, `host status`, `devkit shared` and
  `maintenance history`
- **Then** none names a removed command: the `devkit` bundle's consumption instruction names
  `devkit status --bundles` and `devkit status` for hooks, `spec-orchestrate` has no shared-artifacts section, the
  adaptive project-bundle reference names `devkit status --bundles`, and `devkit sync --check` exits `0` after the
  sync the bundle changes imply

### [AC-09] The Living Spec states the pruned surface
- **Given** the changed `docs/`
- **When** `devkit rules check --ci` runs
- **Then** it passes; CAP-DLV-maintenance-history, CAP-COLL-shared-artifacts, UC-record-a-maintenance-run and
  UC-find-the-latest-maintenance-run are `status: retired` under `docs/_archive/`; the maintenance history and
  shared reference documents are deleted; a new accepted ADR supersedes the maintenance history decisions and the
  shared-artifact decision, each superseded ADR carrying the matching pointer line; and the remaining capabilities,
  architecture, references and glossary state no live maintenance history, shared artifact, `host status`,
  `devkit list` or `devkit recover` behavior

## 5. Assumptions

1. **Notice level** (inferred): `CONFIG_TABLE_DEPRECATED` is a `NOTICE`, so it never changes an exit code; a
   project upgrading devkit keeps its CI green and still sees the action to remove the table.
2. **Local overlay** (inferred): `[shared]` was the only removed table `.devkit/config.local.toml` accepted, so it
   alone gets the pass-through there; a local `[maintenance]` stays `CONFIG_LOCAL_KEY_FORBIDDEN` as before.
3. **`--bundles` payload** (inferred): `devkit status --bundles` prints the former listing unchanged instead of
   merging it into the status report, so a caller migrates by changing the command only.
4. **`--recover` scope** (inferred): `devkit sync --recover` only rolls back and exits; the user runs `devkit sync`
   afterwards, which keeps recovery explicit (decision 6).
5. **Retirement form** (repository precedent, SPEC-remove-mcp): a removed capability or use case moves to
   `docs/_archive/` with `status: retired`; a reference document for deleted code is deleted.
