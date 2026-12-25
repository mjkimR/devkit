---
id: ADR-remove-mcp-surface
title: Remove the MCP surface and keep the CLI as the only route
summary: "For an MCP surface the owner no longer uses, we remove the devkit-mcp package, MCP registration, configuration and execution binding without deprecation and keep the CLI as the only route, to cut maintenance and give agents one route, accepting stale host entries users delete by hand."
proposal: SPEC-remove-mcp
supersedes: [ADR-mcp-runtime-and-shared-artifacts, ADR-package-ownership-and-release-version, ADR-configuration-language-and-rendering, ADR-local-and-pull-request-integration, ADR-proposal-acceptance]
status: accepted
created_at: 2026-12-07
---

# [ADR-remove-mcp-surface] Remove the MCP surface and keep the CLI as the only route

Superseded in part by `ADR-prune-dist-cli-surface`: the clause that shared artifacts stay available through `devkit shared put|get|list|sweep` with the `devkit-shared.lock` store lock; devkit ships no shared artifact store. Its other clauses remain in force.

## 1. Context & Problem Statement

devkit ships an MCP surface: the optional `devkit-mcp` wheel (`devkit mcp serve|setup|remove|status`), the
SDK-free `McpTool` contract in `devkit_core.base`, the `devkit.host.services` entry-point group, checkout-local MCP
registration written by `devkit sync` under the `[mcp] register` configuration key, and a process-local execution
binding that only an MCP server ever set. The owner no longer uses any of it.

Every operation an MCP tool offers already has a `devkit` CLI command, so agents see two routes for the same
operation, and bundle text, guides and the Living Spec describe both. The surface costs a package, a release wheel,
a configuration key, registration code with its own ledger and codes, guard calls in distribution, worktree,
integration and spec handoff code, and their tests. devkit has no external consumers who need a migration period.

## 2. Decision Drivers

- One maintained route per operation, so agents never look for a tool that is not there.
- Less code, packaging, configuration and documentation to maintain and release.
- No behavior change for an operation reached through the CLI.
- No speculative migration or compatibility code for a surface without external consumers.

## 3. Considered Options

- **Remove the whole MCP surface in one change, without deprecation** (selected): the smallest result and one
  route; a clone keeps the MCP server entries an earlier sync wrote until the user deletes them.
- **Keep `devkit-mcp` as an optional package without default registration**: no registration code in sync, but the
  package, contracts, execution binding, guides and tests still need maintenance, and agents still see two routes.
- **Deprecate first, with a warning period for `[mcp]` and `devkit mcp`**: gentler for consumers devkit does not
  have, at the cost of a release carrying both the surface and warning code.
- **Keep the current state**: no work, and the maintenance cost and duplicate routes remain.

## 4. Decision Outcome

We decided to **remove the whole MCP surface in one change, without deprecation**, because it alone leaves one
route per operation and removes the maintenance cost, while the CLI already covers every operation an MCP tool
offered.

- devkit ships no MCP package, server, command or transport: the `devkit-mcp` wheel, `devkit mcp`, the `mcp` extra of
  `devkit-agt`, `devkit_core.base.mcp` and the `devkit.host.services` entry-point group are removed. `devkit mcp` is
  an ordinary unknown command.
- `devkit sync` creates, edits and removes no host MCP registration (`.mcp.json`, `.codex/config.toml`,
  `.agents/mcp_config.json`); `devkit sync --registrations-only`, the registration ledger and every `MCP_*` code are
  removed.
- `mcp` is no longer an accepted configuration key: an `[mcp]` table in `.devkit/config.toml` is an unknown field
  (`CONFIG_INVALID`) and in `.devkit/config.local.toml` a forbidden local key (`CONFIG_LOCAL_KEY_FORBIDDEN`). No
  removed-key warning is added.
- The process-local execution binding (`DEVKIT_MCP_EXECUTION_CONSTRAINT`, `MCP_WORKSPACE_UNAVAILABLE`,
  `MCP_INTERACTIVE_UNAVAILABLE`) and its guard calls are removed; only an MCP server set it, so CLI behavior is
  unchanged.
- Shared artifacts stay available through `devkit shared put|get|list|sweep` alone, and the store initialization
  lock in the Git common directory is `devkit-shared.lock`.
- `devkit worktree start` restores managed assets with one `devkit sync --locked` and runs no registration step.
- Host hooks (`devkit host`, `devkit.host.handlers`) are unchanged.
- This repository's architecture rules have no `mcp` feature layer; a later MCP adapter needs a new decision.
- devkit builds no migration that deletes MCP server entries an earlier sync wrote into a clone's ignored host files;
  those stale entries are the user's to delete.
- `CAP-MCP-runtime-registration` and `OPS-mcp-runtime-refusals` are retired, and the scoped integration capability
  keeps its CLI contract as `CAP-INT-mcp-services`.

Supersedes in part `ADR-mcp-runtime-and-shared-artifacts`: the MCP runtime and project registration clauses apart from the Host approval clause, the general status and registration diagnosis clauses, and the MCP methods, MCP tools and MCP call limits of the shared artifacts clauses. The Host approval clause, the shared artifacts clauses for the CLI and the weekly report clauses remain in force.

Supersedes in part `ADR-package-ownership-and-release-version`: the MCP runtime clause, the SDK-free MCP contracts of `devkit_core.base` and the `devkit-mcp` pin in the foundation clauses, the `mcp` feature layer, the `devkit.host.services` `integration` entry point and the execution binding kept in the distribution's project feature. All other decisions remain in force.

Supersedes in part `ADR-configuration-language-and-rendering`: the retained MCP service workspace binding clause, the MCP mapping of `auto` to English, the runtime owning-workspace propagation sentence and the MCP-first discovery and connection of local text and the clause that installation guides distinguish cloud setup from optional local onboarding. Its other clauses remain in force.

Supersedes in part `ADR-local-and-pull-request-integration`: the statement that local text keeps MCP-first discovery and connection. Its other clauses remain in force.

Supersedes in part `ADR-proposal-acceptance`: the Consequences statements that local missing MCP tools pause dependent work and request connection and that MCP-invisible template work stays separate. Its other decisions remain in force.

## 5. Consequences

- **Positive**: one route per operation; one package, one configuration key, the registration code and the
  execution guards fewer to maintain, release and test.
- **Negative / Risks**: a project with `[mcp]` in its configuration fails with `CONFIG_INVALID` until the table is
  deleted. A clone that ran an earlier sync keeps a `devkit` MCP server entry that starts a command which no longer
  exists; the host reports it as failing.
- **Follow-ups**: when a user reports a failing `devkit` MCP server entry, they delete it from `.mcp.json`,
  `.codex/config.toml` or `.agents/mcp_config.json`; the install guides say so.

## 6. Confirmation

The acceptance criteria AC-01 to AC-09 of `SPEC-remove-mcp`: CLI tests for the unknown `devkit mcp` command, sync
writing no host MCP file and the `--registrations-only` usage error; configuration tests for `[mcp]`; the worktree
lifecycle test asserting one `--locked` sync; `RULE-architecture` without an `mcp` layer; `devkit rules check` over
`docs/`; and review that `CAP-HOST-lifecycle-observation`, `CAP-DIST-sync-and-transactions`,
`CAP-COLL-shared-artifacts` and `CAP-WT-task-worktrees` state no MCP behavior.
