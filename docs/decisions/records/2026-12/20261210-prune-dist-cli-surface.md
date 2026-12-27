---
id: ADR-prune-dist-cli-surface
title: Prune the devkit CLI to one route per question
summary: "For CLI surfaces the owner no longer uses or that duplicate another command, we delete maintenance history and shared artifacts, drop host status and fold list and recover into status --bundles and sync --recover, to cut maintenance and give agents one route, accepting renamed commands."
proposal: SPEC-cli-prune-dist
supersedes: [ADR-opt-in-maintenance-history, ADR-history-branch-publication, ADR-inspected-state-identity, ADR-mcp-runtime-and-shared-artifacts, ADR-remove-mcp-surface, ADR-internal-repository-viewer, ADR-remove-unused-cli-options-without-shims]
status: accepted
created_at: 2026-12-10
---

# [ADR-prune-dist-cli-surface] Prune the devkit CLI to one route per question

## 1. Context & Problem Statement

The `devkit` command line carries five surfaces that no workflow uses or that repeat another command:

- `devkit maintenance history {init,start,finish,publish,update,list,get}` records maintenance runs on a dedicated
  GitHub history branch (`ADR-history-branch-publication`, `ADR-inspected-state-identity`,
  `ADR-opt-in-maintenance-history`); no playbook or workflow calls it.
- `devkit shared {put,get,list,sweep}` stores expiring shared artifacts (`ADR-mcp-runtime-and-shared-artifacts`,
  kept on the CLI by `ADR-remove-mcp-surface`); its only artifact kind, `proposal-review`, has no producer outside
  its own test fixtures.
- `devkit host status` repeats the hook report that `devkit status` already returns under `host_hooks`.
- `devkit list` and `devkit status` share one use-case module and answer two halves of one question.
- The hidden `devkit recover` is the only way to roll back an interrupted sync, yet it is a separate top-level command
  that `devkit sync` has to point to.

Each surface costs code, configuration keys, template entries, reference tables and tests, and widens the command set
an agent must learn. devkit has no external consumers who need a migration period for the commands; a project
configuration can still hold a `[maintenance]` or `[shared]` table written for the removed features.

## 2. Decision Drivers

- One command per question, so guidance and `[FIX]` hints name a single route.
- Less code, configuration and documentation to maintain.
- Upgrading devkit never breaks an existing project configuration.
- Recovery from an interrupted sync stays an explicit step.
- No speculative compatibility shim for a command without external consumers
  (`ADR-remove-unused-cli-options-without-shims`).

## 3. Considered Options

- **Delete the unused features, merge the duplicate commands and accept leftover tables as a deprecated
  pass-through** (selected): one route per question and no broken configuration, at the cost of a small deprecated
  table list.
- **Delete the features and reject leftover tables as unknown fields (`CONFIG_INVALID`)**, as
  `ADR-remove-mcp-surface` did for `[mcp]`: no deprecated list to keep, but every command fails in a project that
  kept the table until the user deletes it.
- **Keep the removed commands as hidden aliases**: no caller changes, but the duplicate routes and their tests remain.
- **Run recovery automatically inside `devkit sync`**: one fewer step, but a sync could silently roll back files the
  user has not reviewed.
- **Keep the current state**: no work, and the maintenance cost and duplicate routes remain.

## 4. Decision Outcome

We decided to **delete the unused features, merge the duplicate commands and accept leftover tables as a deprecated
pass-through**, because it alone gives one route per question while keeping every existing configuration working.

- devkit ships no maintenance history feature: `devkit_agt.features.maintenance_history`, the `devkit maintenance`
  command and every `HISTORY_*` code are removed, and `maintenance` is neither a command entry point nor a harness
  command name, so `devkit maintenance` is an ordinary unknown command.
- devkit ships no shared artifact store: `devkit_dist.features.shared`, the `devkit shared` command, the
  `devkit.shared.adapters` entry-point group, `DEVKIT_SHARED_ADAPTER` and every `SHARED_*` code are removed.
- A `[maintenance]` or `[shared]` table in `.devkit/config.toml`, and a `[shared]` table in
  `.devkit/config.local.toml`, is a deprecated pass-through: no command reads it or fails on it, and
  `devkit config show`, `devkit status` and `devkit sync` report one `CONFIG_TABLE_DEPRECATED` notice per table per
  file, targeting the file, whose fix is to remove the table. → `CAP-DIST-sync-and-transactions` Deprecated
  configuration tables (MUST)
- Neither table appears in the configuration template, the template lookup or the effective configuration: there is
  no default `shared.adapter` and no `maintenance` template entry point. → `CAP-DIST-sync-and-transactions`
  Deprecated configuration tables (MUST)
- devkit builds no migration that rewrites the configuration or deletes an existing history branch or shared artifact
  store; both are the user's to remove.
- `devkit host status` is removed; `devkit status` reports each recorded hook under `host_hooks` with its problems
  under `errors`. `devkit host hook`, the `hook` asset kind and hook synchronization, receipt and manifest wiring are
  unchanged. → `CAP-HOST-lifecycle-observation` §5 (MUST)
- `devkit list` is removed; `devkit status --bundles` prints the same JSON listing (`installed`,
  `synchronized_assets`, `seeded`, `overrides`, `notices`) with the same exit codes, and every hint that named
  `devkit list` names `devkit status --bundles`. → `CAP-DIST-sync-and-transactions` Readiness Gate (MUST)
- The hidden `devkit recover` is removed; `devkit sync --recover` performs the same explicit rollback, prints
  `[RECOVER: files=<n>]` or `{"recovered_files": <n>}`, refuses any other selection or mode flag with
  `ARGUMENT_INVALID`, and keeps `RECOVERY_BLOCKED` unchanged; `TRANSACTION_PENDING` and the legacy-journal refusal
  name `sync --recover`. `devkit sync` never rolls back a journal on its own. → `CAP-DIST-sync-and-transactions` §3
  Recovery (MUST)
- The removed commands answer with click's usage error (exit `2`) and no stand-in; only the leftover configuration
  tables keep a pass-through, because a configuration file outlives a devkit upgrade while a command call does not.
- `CAP-DLV-maintenance-history`, `CAP-COLL-shared-artifacts`, `UC-record-a-maintenance-run` and
  `UC-find-the-latest-maintenance-run` are retired.

Supersedes in part `ADR-opt-in-maintenance-history`: every decision (explicit opt-in history composition, independent default playbooks and frozen evidence for selected history runs); devkit ships no maintenance history.

Supersedes in part `ADR-history-branch-publication`: every decision (history publication on a parentless GitHub branch through the Git Database API, its root, retry, amendment, authority and secret-check clauses); devkit ships no maintenance history.

Supersedes in part `ADR-inspected-state-identity`: every decision (inspected-state identity for maintenance runs); devkit ships no maintenance history.

Supersedes in part `ADR-mcp-runtime-and-shared-artifacts`: the shared artifacts clauses for the CLI and their Shared artifacts consequences; devkit ships no shared artifact store. The Host approval clause and the weekly report clauses remain in force.

Supersedes in part `ADR-remove-mcp-surface`: the clause that shared artifacts stay available through `devkit shared put|get|list|sweep` with the `devkit-shared.lock` store lock; devkit ships no shared artifact store. Its other clauses remain in force.

Supersedes in part `ADR-internal-repository-viewer`: the consequence that a `proposal-review` artifact stays readable through `devkit shared` commands; no shared artifact store exists. Its other decisions remain in force.

Supersedes in part `ADR-remove-unused-cli-options-without-shims`: the clause that `devkit host status` inspects the one supported host without a `--host` option; `devkit host status` is removed and `devkit status` reports host hooks. Its other clauses remain in force.

## 5. Consequences

- **Positive**: one command per question; two features, their configuration tables, codes, references and tests
  fewer to maintain.
- **Negative / Risks**: a script calling `devkit list`, `devkit recover` or `devkit host status` fails with a usage
  error until it names the new route. A project keeps a deprecated table, with its notice on every status, sync and
  configuration read, until the user deletes it. Handler validity is no longer checked before dispatch: `devkit status`
  inspects registrations without loading handlers, so a missing or failing handler shows only in the
  `HOST_HOOK_DISPATCH_FAILED` warning when its event runs.
- **Follow-ups**: remove `DEPRECATED_TABLES` and the notice when a later decision makes the leftover tables unknown
  fields; that decision states the trigger.

## 6. Confirmation

`ADR-shared-code-discovery` later gives the name `devkit shared` to the map of shared code. The artifact store and its commands stay removed.

The acceptance criteria AC-01 to AC-09 of `SPEC-cli-prune-dist`: CLI tests for the unknown `devkit maintenance`,
`devkit shared`, `devkit host status`, `devkit list` and `devkit recover` commands; configuration tests for leftover
tables, the template and the effective configuration; `devkit status --bundles` and `devkit sync --recover` tests;
`packages/devkit/tests/integration/package/test_documented_codes.py`; and `devkit rules check` over `docs/`. Restated
by `CAP-DIST-sync-and-transactions` and `CAP-HOST-lifecycle-observation`.
