---
id: SPEC-remove-mcp
title: Remove the MCP surface
summary: Delete the unused devkit-mcp package, MCP registration and every MCP reference; shared artifacts stay on the devkit shared CLI.
status: in-progress
created: 2026-12-07
related_capabilities:
  - CAP-MCP-runtime-registration
  - CAP-HOST-lifecycle-observation
  - CAP-DIST-sync-and-transactions
  - CAP-COLL-shared-artifacts
  - CAP-WT-task-worktrees
related_usecases:
  - UC-drive-development-to-integration
workflow: sdd-spec-feature
---

# [SPEC-remove-mcp] Remove the MCP surface

## 1. Problem Statement & Motivation

The repository ships an MCP surface (the `devkit-mcp` package, MCP runtime registration through `devkit sync` and
the `mcp.register` configuration key, and bundle text naming MCP tools such as `shared_put`, `shared_get` and
`shared_list`) that the owner no longer uses. It adds a package, a configuration surface, documentation and tests
to maintain, and gives agents two routes for the same operation.

Agreed intent (user): remove the MCP surface completely in one change, with no deprecation period. Every operation
an MCP tool offered stays available through the existing `devkit` CLI (`devkit shared put|get|list` for shared
artifacts). Scope is the whole repository: packages, `devkit-dist` registration and projection, bundle assets,
configuration, Living Spec (capabilities, architecture; a new ADR superseding the MCP decisions), guides, scripts,
CI/release tooling, tests and lock files.

The MCP surface spans these parts, all removed:

- the `devkit-mcp` wheel (`devkit mcp serve|setup|remove|status`), its `devkit.mcp.registrations` provider, the
  `mcp` extra of `devkit-agt`, the uv workspace member and its lock entries;
- the SDK-free `devkit_core.base.mcp.McpTool` contract and the `devkit.host.services` entry-point group with the
  shared-artifact tool declarations of `devkit-dist`;
- the checkout-local registration of `devkit-dist` (`.mcp.json`, `.codex/config.toml`, `.agents/mcp_config.json`
  writes, its ledger, `devkit sync --registrations-only`, the `MCP_*` registration notices) and the `[mcp] register`
  key of `.devkit/config.toml` and `.devkit/config.local.toml`;
- the process-local MCP execution binding (`devkit_dist.features.project.repositories.invocation` and
  `devkit_dist.features.project.usecases.invocation`: `ExecutionBinding`, `guard_execution`,
  `capture_terminal_removal`, `constraint_environment`, `DEVKIT_MCP_EXECUTION_CONSTRAINT`, `MCP_WORKSPACE_UNAVAILABLE`,
  `MCP_INTERACTIVE_UNAVAILABLE`), which only an MCP server ever bound, and the guard calls it put in distribution,
  worktree, integration and spec handoff code;
- the `devkit mcp` extra-command stand-in (`EXTRA_COMMAND_UNAVAILABLE`), MCP-only error classes and codes;
- the `mcp` transport layer of this repository's architecture rules (`devkit-dev`), MCP smoke and selection entries
  in `scripts/` and `tests/e2e/`, and MCP text in bundle assets, guides, READMEs and the Living Spec.

## 2. User Stories

- **US-1**: As the owner, I want devkit to ship no MCP package, registration or configuration so that there is one
  maintained route (the CLI) for every operation.
- **US-2**: As an agent, I want bundle guidance to name only `devkit shared put|get|list` for shared artifacts so
  that I never look for MCP tools that do not exist.
- **US-3**: As a maintainer, I want the Living Spec to state that devkit has no MCP surface, with the reversal
  recorded in an ADR, so that later work does not rebuild against retired contracts.

## 3. Non-Goals

1. **No replacement transport**: no new server, plugin or protocol replaces MCP.
2. **No deprecation shim**: no transitional warning period for `mcp.register`; how an old config value is treated is
   settled in this spec's contract.
3. **No unrelated cleanup**: general code cleanup is a separate unit (`code-cleanup`).
4. **History stays**: completed specs, `docs/materials/` and superseded ADR bodies keep their historical MCP text.
5. **No stale-entry migration**: devkit builds no migration that deletes MCP server entries an earlier `devkit sync`
   wrote into a clone's ignored host files; the user deletes them (recorded as a follow-up).
6. **Generic MCP mentions stay**: the opt-in `devkit-catalog` bundles (`cli-tool`, `command-design`) and the
   `devkit-adaptive` import guidance describe MCP as a technology of *other* projects; they are not devkit's MCP
   surface and are unchanged.
7. **Release records stay**: the sealed release plan `scripts/releases/pending.json` describes the published
   v0.1.6 package set and is not rewritten; the next release prepares its own package set.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] The package and its packaging are gone
- **Given** the change is applied
- **When** the workspace is inspected and `uv lock --check` runs
- **Then** `packages/devkit-mcp/` does not exist, no `pyproject.toml` names `devkit-mcp`, `devkit_mcp` or an `mcp`
  extra, `uv.lock` has no `devkit-mcp` package, and `uv lock --check` exits `0`

### [AC-02] `devkit mcp` is an ordinary unknown command
- **Given** an installation of the changed packages
- **When** `devkit mcp status` runs
- **Then** it exits `2` with click's unknown-command usage error, and no stand-in reports
  `EXTRA_COMMAND_UNAVAILABLE`; that code, `ExtraCommandUnavailableError`, `MCP_INSTALL_FIX` and `MCP_REQUIREMENT` no
  longer exist

### [AC-03] Sync writes no host MCP registration
- **Given** a devkit project selecting the `claude`, `codex` and `antigravity` agents with no `[mcp]` table
- **When** `devkit sync`, `devkit sync --locked` and `devkit sync --check` run
- **Then** none creates, edits or removes `.mcp.json`, `.codex/config.toml` or `.agents/mcp_config.json`, none
  reports a code starting with `MCP_` or a `[MCP_REGISTRATION: ...]` line, and `devkit sync --registrations-only`
  exits `2` with a no-such-option usage error

### [AC-04] An `[mcp]` table is an unknown configuration key
- **Given** `.devkit/config.toml` containing `[mcp]` with `register = false`
- **When** any command reads the configuration (for example `devkit config show`)
- **Then** it fails with `CONFIG_INVALID` naming `mcp` among the unknown fields (exit `2`), exactly as for any other
  unknown top-level key; the same table in `.devkit/config.local.toml` fails with `CONFIG_LOCAL_KEY_FORBIDDEN`; and
  the effective configuration of a project without the table has no `mcp` key

### [AC-05] Shared artifacts keep the CLI only
- **Given** a devkit project
- **When** `devkit shared put`, `devkit shared get` and `devkit shared list` run
- **Then** they behave as before this change (their existing tests pass unchanged in intent), no installed package
  declares a `devkit.host.services` entry point, and every bundle asset that mentions shared artifacts names only
  `devkit shared put|get|list`, never `shared_put`, `shared_get`, `shared_list` or an MCP tool

### [AC-06] No MCP execution binding remains
- **Given** the changed source tree
- **When** the packages are imported and `rg` searches `packages/`, `tools/`, `scripts/` and `tests/`
- **Then** `devkit_core.base.mcp`, `devkit_dist.features.shared.mcp`, `devkit_dist.features.host.usecases.registrations`
  and the two `invocation` modules do not exist, `DEVKIT_MCP_EXECUTION_CONSTRAINT` and the codes
  `MCP_WORKSPACE_UNAVAILABLE`, `MCP_INTERACTIVE_UNAVAILABLE` and `HOST_MCP_FAILED` are not raised anywhere, and
  distribution, worktree, integration and spec handoff behavior outside an MCP server is unchanged (their existing
  tests pass)

### [AC-07] Worktree setup restores assets without registration
- **Given** `devkit worktree start` creating a new worktree
- **When** setup restores managed assets
- **Then** it runs `devkit sync --locked` once and no `--registrations-only` sync

### [AC-08] The Living Spec states no MCP surface
- **Given** the changed `docs/`
- **When** `devkit rules check --ci` runs
- **Then** it passes; CAP-MCP-runtime-registration and OPS-mcp-runtime-refusals are `status: retired` under
  `docs/_archive/`; the scoped integration capability (ID CAP-INT-mcp-services, title "Scoped CLI Integration")
  keeps its CLI contract with its MCP-only paragraph removed; a new accepted ADR supersedes in part the MCP clauses of the earlier ADRs,
  each of which carries the matching "Superseded in part by" line; and CAP-HOST-lifecycle-observation,
  CAP-DIST-sync-and-transactions, CAP-COLL-shared-artifacts, CAP-WT-task-worktrees and the architecture documents
  state no live MCP behavior

### [AC-09] Guides and repository docs name no MCP route
- **Given** the changed `guides/`, `README.md`, `AGENTS.md`, package READMEs and `docs/development/`
- **When** they are searched for `mcp` (case-insensitive)
- **Then** `guides/install/mcp.md` does not exist, no install or setup step registers or runs an MCP server, the
  `AGENTS.md` package list and layer list name no MCP package or layer, and every remaining hit outside history,
  superseded ADR text, the new ADR and the generic mentions of Non-Goal 6 is justified in `reconcile.md`

## 5. Assumptions

1. **Removed-key treatment** (Host default, recorded): the configuration loader has no removed-key handling; it
   rejects every unknown top-level key with `CONFIG_INVALID` and every unlisted local key with
   `CONFIG_LOCAL_KEY_FORBIDDEN`. Dropping `mcp` from the accepted keys gives the standard treatment (AC-04) without a
   new warning path. The repository's own `.devkit/config.toml` has no `[mcp]` table and devkit has no external
   consumers.
2. **Stale host entries** (Host default, recorded): only the registration code being deleted (its ownership ledger
   under `.devkit/transient/mcp/`) ever removed devkit's MCP server entries; sync's managed-asset ownership does not
   cover host MCP files. After this change nothing removes an entry an earlier sync wrote; per the Host default this
   is a follow-up note, not migration logic (Non-Goal 5).
3. **Integration capability keeps a live contract and its ID**: CAP-INT-mcp-services is titled "Scoped CLI
   Integration" and owns the current `devkit integration prepare|integrate` contract, which this change keeps, so it
   is not retired: its MCP-only paragraph is removed. Its ID is also kept: a rename was tried, but open feedback
   records under `specs/` (outside this Unit's write scope) cite the old ID, and `RULE-document-reference` rejects an
   alias citation in them. Renaming the ID is a follow-up for the Host.
4. **Execution binding is MCP-only**: only the MCP server ever set the binding, and the child constraint variable is
   exported only from a bound context, so outside MCP every guard is a no-op; removing the binding and its calls
   changes no CLI behavior (AC-06).
5. **Shared lock file name**: the shared-artifact store initialization lock `devkit-mcp.lock` in the Git common
   directory is renamed to `devkit-shared.lock`; registration no longer shares it.
6. **Architecture layer**: with no MCP module left in this repository, the `mcp` layer is removed from the
   `devkit-dev` architecture and use-case boundary rules and from `AGENTS.md`; a later MCP adapter would need a new
   decision.
