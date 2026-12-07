---
id: PLAN-remove-mcp
spec: SPEC-remove-mcp
---

# Technical Plan: `SPEC-remove-mcp` Remove the MCP surface

## 1. Constitution & Invariant Review

- `SPEC-remove-mcp` reverses accepted MCP decisions, so a new ADR (ADR-remove-mcp-surface,
  `docs/decisions/2026-12/20261207-remove-mcp-surface.md`) is written before the Living Spec reflection lands. It
  supersedes in part:
  - `ADR-mcp-runtime-and-shared-artifacts`: the independent MCP runtime, project registration, environment guard and
    MCP status clauses; shared artifacts and report publication stay in force, so the ADR stays `accepted` with a
    "Superseded in part by" line.
  - `ADR-package-ownership-and-release-version`: the MCP runtime package clause, the `mcp` extra of `devkit-agt`, the
    SDK-free MCP contracts of `devkit_core.base` and the `mcp` feature layer.
  - `ADR-configuration-language-and-rendering`: the retained-MCP workspace binding and MCP language clauses.
  - Any further accepted ADR whose in-force decision clause names the MCP runtime, registration or binding
    (determined while writing; passing mentions in context or rejected options are history and stay).
- `ARCH-05-2-components` and `AGENTS.md` list `mcp` as a feature layer and `devkit-mcp` as a package; both change
  with the ADR. `ARCH-04-1-ecosystem-boundaries`, `ARCH-05-1-containers`, `ARCH-05-3-command-plugins` and
  `ARCH-05-4-distribution-components` describe the MCP container and registration and are rewritten.
- No new feature edge is added to `.devkit/architecture.toml`; entries naming `devkit_mcp` or
  `devkit_dist.features.shared.mcp` are removed by the orchestrator (a reserved `.devkit` path).

## 2. Architecture Overview & Impact

| Component | Change |
| --- | --- |
| `packages/devkit-mcp` | Deleted with its tests. |
| Root `pyproject.toml`, `uv.lock`, `packages/devkit/pyproject.toml` | Workspace member, pyright/pytest paths, the `mcp` extra and the dev-group `mcp` extra removed; lock regenerated with `uv lock`. |
| `devkit_core.base.mcp` | Deleted (`McpTool`); README and package tests drop it. |
| `devkit_dist.cli` / `base.errors` | `EXTRA_COMMANDS`, `_extra_unavailable`, `ExtraCommandUnavailableError`, `MCP_INSTALL_FIX`, `MCP_REQUIREMENT` removed; `devkit mcp` falls to click's unknown command. |
| `devkit_dist.features.host` | `usecases/registrations.py` deleted (its `require_project` precondition, still used by `host status`, moves to the host feature without MCP naming); `HostMcpError`, `HostMcpInputError` removed; the `devkit.host.services` group is dropped from `devkit-dist`'s entry points. Hooks (`devkit.host.handlers`) are unchanged. |
| `devkit_dist.features.shared` | `mcp.py` deleted; the store lock becomes `devkit-shared.lock`; docstrings name the CLI only. |
| `devkit_dist.features.project` | `repositories/invocation.py`, `usecases/invocation.py` and `models/invocation.InvocationBinding` deleted (`devkit_command` stays); `approval_language` reads the executor directly; `RUNTIME_TABLES` and the local-key allow-list drop `mcp`. |
| `devkit_dist.features.distribution` | `FIELDS` drops `mcp`; sync drops the registration step, `--registrations-only`, `McpRegistrationPendingNotice` and the `MCP_REGISTRATION_UNRECONCILED` check; `guard_execution` calls removed from sync, transaction and snapshots. |
| `devkit_agt.features.worktree` / `integration` | The registrations-only sync after locked restoration, `constraint_environment`, `guard_execution` and `capture_terminal_removal` calls removed. |
| `devkit_spec.features.delivery` | `guard_execution` calls removed from native handoff and plan accept; `spec-orchestrate` text names only `devkit shared put|get|list`. |
| `tools/devkit-dev` | `mcp` removed from the architecture and use-case-boundary layer sets, instructions and README. |
| `scripts/`, `tests/e2e/` | `devkit-mcp` removed from module lists, affected-test ownership, release install sets and the consumer smoke; `tests/e2e/smoke_mcp.py` deleted. |
| Docs | See section 5. |

No new dependency is added. `devkit-dist` loses no dependency (it never depended on the MCP SDK).

## 3. Storage & State Management

- No persisted format is introduced. The removed registration ledger `.devkit/transient/mcp/registrations.json` and
  journal stay untouched in existing clones (ignored transient state); nothing reads them any more.
- The shared-store initialization lock in the Git common directory is renamed from `devkit-mcp.lock` to
  `devkit-shared.lock` (`SPEC-remove-mcp` Assumption 5); it holds no data.

## 4. Error Handling & Edge Cases

- `[mcp]` in `.devkit/config.toml` raises the existing `CONFIG_INVALID` (`config: unknown fields: ['mcp']`); in
  `.devkit/config.local.toml` the existing `CONFIG_LOCAL_KEY_FORBIDDEN`. No new code.
- Codes removed: `EXTRA_COMMAND_UNAVAILABLE`, `MCP_REGISTRATION_PENDING`, `MCP_REGISTRATION_UNRECONCILED`,
  `MCP_REGISTRATION_CONFLICT`, `MCP_REGISTRATION_INTERRUPTED`, `MCP_LEDGER_UNIGNORED`, `MCP_CHECKOUT_REQUIRED`,
  `MCP_REGISTRATION_UNAVAILABLE`, `MCP_HOST_UNSUPPORTED`, `MCP_REGISTRATION_SHADOWED`, `MCP_EXCLUSIONS_RETAINED`,
  `MCP_RUNTIME_UNAVAILABLE`, `MCP_WORKSPACE_UNAVAILABLE`, `MCP_INTERACTIVE_UNAVAILABLE`, `HOST_MCP_FAILED`,
  `HOST_MCP_ARGUMENT_INVALID` and every code only `devkit-mcp` raised. Reference code tables drop them.
- Stale host entries in existing clones are not removed (`SPEC-remove-mcp` Assumption 2); the guides tell the user
  to delete the `devkit` server entry from `.mcp.json`, `.codex/config.toml` or `.agents/mcp_config.json` by hand.

## 5. Living Spec, design, domain and operations

- **Capabilities**: CAP-MCP-runtime-registration retired and moved to `docs/_archive/capabilities/mcp/`.
  CAP-INT-mcp-services renamed to CAP-INT-scoped-cli-integration (alias kept, file moved, MCP-only clauses
  removed, contract markers in tests updated). CAP-HOST-lifecycle-observation, CAP-DIST-sync-and-transactions,
  CAP-DIST-agent-projections, CAP-COLL-shared-artifacts, CAP-WT-task-worktrees and the other capabilities with MCP
  statements rewritten in place to current behavior.
- **Operations**: OPS-mcp-runtime-refusals retired to `docs/_archive/operations/`; its routing applies to nothing
  that remains.
- **Use cases**: UC-drive-development-to-integration and the other use cases drop MCP references.
- **Design and domain**: no design or domain document owns an MCP format (checked with `rg -il mcp docs/design
  docs/domain`: no `docs/design` or `docs/domain` hit); the glossary drops MCP terms.
- **Architecture**: every `docs/architecture/` document with an MCP statement (introduction, ecosystem boundaries,
  delivery policy, containers, components, command plugins, distribution components, runtime, deployment, agent output)
  rewritten to the package set without `devkit-mcp`.
- **Development references**: code tables and command tables drop removed codes and commands.

## 6. Verification & Test Plan

- Per task: the package's affected tests through `just test-affected` and focused `uv run pytest` runs named in
  `tasks.md`.
- Final combined tree: `just lint-check`, `just check`, `just test-affected --base 89d5fe4d2` (keeping its
  `mode=full` fallback), `just test-dist`, `uv run devkit rules check --ci --base 89d5fe4d2`,
  `uv run devkit sync --check`, `uv lock --check`, and the AC-09 grep:
  `rg -n -i 'mcp' --glob '!specs/**' --glob '!docs/materials/**' --glob '!docs/proposals/**' --glob '!handbook/**' --glob '!uv.lock'`
  with each remaining hit justified in `reconcile.md`.
- AC-02 and AC-03 are covered by CLI tests in `devkit-dist` (unknown `mcp` command, no host file written by sync,
  `--registrations-only` usage error); AC-04 by configuration tests; AC-07 by the worktree lifecycle test asserting a
  single `--locked` sync.
