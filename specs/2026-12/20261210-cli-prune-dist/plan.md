---
id: PLAN-cli-prune-dist
spec: SPEC-cli-prune-dist
---

# Technical Plan: `SPEC-cli-prune-dist` Prune devkit-dist CLI: maintenance history, shared, host status, list, recover

## 1. Constitution & Invariant Review

- **Changed decisions need an ADR.** `ADR-opt-in-maintenance-history`, `ADR-history-branch-publication` and
  `ADR-inspected-state-identity` decide the maintenance history feature; the shared artifacts clauses for the CLI of
  `ADR-mcp-runtime-and-shared-artifacts` (kept in force by `ADR-remove-mcp-surface`) decide the shared store. A new
  accepted ADR, ADR-prune-dist-cli-surface, supersedes the three maintenance history ADRs and, in part, the
  shared-artifact CLI clauses of `ADR-mcp-runtime-and-shared-artifacts` and the "shared artifacts stay on the CLI"
  clause of `ADR-remove-mcp-surface`; it also records the leftover-table pass-through and the two command merges.
  Each superseded ADR gains only its "Superseded by" pointer line (a metadata repair).
- **No-shim CLI removal** (`ADR-remove-unused-cli-options-without-shims`): removed commands answer with click's
  usage error, no stand-in. The leftover configuration tables are the one deliberate pass-through (user decision
  3), recorded in the new ADR.
- **Architecture** (`ARCH-05-2-components`, `.devkit/architecture.toml`): deleting two features removes their
  package entries, feature edges and public modules; no new feature, layer or edge is added. `HARNESS_COMMANDS`
  loses `maintenance`; the built-in command table loses `list`, `recover` and `shared`.
- **Hooks** (`CAP-HOST-lifecycle-observation`): `InspectHost` stays as the use case `devkit status` calls; only the
  CLI adapter `devkit host status` goes.

## 2. Architecture Overview & Impact

| Component | Change |
| --- | --- |
| `devkit_agt.features.maintenance_history` | deleted with its tests, test support (`testsupport/history.py`, the `layering.py` entry) and the `maintenance` entries of `packages/devkit/pyproject.toml` (`devkit.commands`, `devkit.config_tables`) |
| `devkit_dist.features.shared` | deleted with `tests/integration/features/shared/` |
| `devkit_dist/cli.py` | `COMMANDS` drops `list`, `recover`, `shared`; `HARNESS_COMMANDS` drops `maintenance`; docstring updated |
| `distribution/cli/selection.py`, `cli/app.py` | `list_resources` and `recover` commands removed; `status --bundles` and `sync --recover` added |
| `host/cli.py` | `status` subcommand removed; the group keeps the hidden `hook` |
| `distribution/services/installation/config.py` | `RESERVED_TABLES` drops `maintenance`; `DEPRECATED_TABLES = ("maintenance", "shared")` stay in `FIELDS` as pass-through; the `[shared]` template entry goes; the `[presets]` help names `devkit status --bundles` |
| `project/repositories/local_config.py` | `RUNTIME_TABLES` drops `shared`; local keys keep `shared` as pass-through; the effective configuration drops deprecated tables |
| hints | `PendingTransactionError.fix`, `LEGACY_JOURNAL_FIX`, the `SELECTION_INVALID` fix of `manifest.py`, host error fixes naming `host status` |
| bundle sources | `devkit` bundle `consumption.md`; `spec-orchestrate/SKILL.md` "Shared artifacts" section; adaptive `project-bundle.md` `devkit list` lines |
| Living Spec | retire two capabilities and two use cases, delete two reference documents, new ADR, rewrite affected capabilities, architecture, references, glossary, guides and package READMEs |

No new dependency.

## 3. Component & Interface Design

```text
devkit status [-w DIR] [--bundles]        # --bundles: the former `devkit list` JSON and exit semantics
devkit sync [-w DIR] [--format text|json] --recover
    text:  [RECOVER: files=<n>]
    json:  {"recovered_files": <n>}
    --recover with --agent/--no-agents/--preset/--no-save/--dry-run/--check/--locked -> ARGUMENT_INVALID (exit 2)
```

```python
# devkit_dist.features.project (models + service; owner of configuration file reading)
DEPRECATED_TABLES = ("maintenance", "shared")      # top-level tables accepted and never read
class ConfigTableDeprecatedNotice(ConfigError):     # code "CONFIG_TABLE_DEPRECATED", Level.NOTICE
    ...                                             # target_files=[<config file>], fix: remove the [<table>] table
def deprecated_table_notices(root: Path) -> list[AdvisoryError]  # one per table per file, config.toml first
```

`devkit config show`, `devkit status` (both forms keep their own notice lists; `--bundles` adds them to the listing
notices) and `devkit sync` (the `SyncResult` notices, like `language_notices`) append `deprecated_table_notices`.

New codes and formats and their owners: `CONFIG_TABLE_DEPRECATED` (documented in
`docs/development/reference/distribution.md`, rule in `CAP-DIST-sync-and-transactions`); the `[RECOVER: ...]`
sentinel and the `--recover` and `--bundles` flags (`CAP-DIST-sync-and-transactions`, reference
`distribution.md`).

## 4. Error Handling & Edge Cases

- A deprecated table of any shape (table, scalar, array) passes `_known_fields`; it is excluded from the merge and
  from `sources`, so no reader sees it and an overlay type mismatch on it cannot occur.
- `[maintenance]` in `.devkit/config.local.toml` stays `CONFIG_LOCAL_KEY_FORBIDDEN` (it was never a local key).
- `sync --recover` takes the exclusive project lock (`RecoverProject`); `RecoveryError` keeps `RECOVERY_BLOCKED`,
  `Retry.UNSAFE` and its exit; a legacy journal keeps its refusal with the updated fix.
- `devkit list`, `devkit recover`, `devkit shared`, `devkit host status` and `devkit maintenance` become ordinary
  unknown commands (exit `2`); `maintenance` is no longer a harness name, so no `HARNESS_COMMAND_UNAVAILABLE`.
- `test_documented_codes.py` requires every remaining code to be documented and lets removed `HISTORY_*` and
  `SHARED_*` codes leave the reference with their sources.

## 5. Living Spec Impact

| Responsibility | Affected IDs / files | Action |
| --- | --- | --- |
| Capabilities | CAP-DLV-maintenance-history, CAP-COLL-shared-artifacts | move to `docs/_archive/capabilities/`, `status: retired` |
| Use cases | UC-record-a-maintenance-run, UC-find-the-latest-maintenance-run | move to `docs/_archive/usecases/`, `status: retired` |
| Decisions | new ADR-prune-dist-cli-surface; pointer lines in the superseded ADRs | add / metadata repair |
| Capabilities (rewrite) | `CAP-DIST-sync-and-transactions` (recover, status, list, config tables), `CAP-HOST-lifecycle-observation` (host status), `CAP-WT-task-worktrees`, `CAP-VIEW-repository-viewer` (shared read route), `CAP-DIST-content-packages`, `CAP-DIST-context-and-playbooks`, `CAP-ADV-agent-advisory-protocol` (examples) | rewrite the affected statements |
| Link repair | capabilities citing the retired IDs (`CAP-DLV-drift-reconciliation`, `CAP-DLV-performance-pass`, `CAP-DLV-review-refactor`, `CAP-DLV-test-management`, `CAP-DLV-weekly-report`, `CAP-DLV-backlog-and-milestones`) | drop or reword the citation only |
| Architecture | `ARCH-05-2-components`, `ARCH-05-1-containers`, `ARCH-05-3-command-plugins`, `ARCH-06-runtime-view` | remove the features and command names |
| Operations | `OPS-host-hook-dispatch-routing` | route through `devkit status` `host_hooks` |
| References | delete `maintenance-history.md`, `shared.md`; rewrite `host.md`, `distribution.md`, `README.md` | delete / rewrite |
| Steering | `docs/steering/glossary.md` (Shared artifact, maintenance history terms) | remove the terms |
| Guides, READMEs | `guides/INSTALL_GUIDE.md`, `guides/install/existing-repository.md`, `guides/install/bundle-recommendations.md`, `packages/devkit/README.md`, `packages/devkit-dist/README.md`, `packages/devkit-catalog/README.md` | name the remaining commands |

Unaffected: `CAP-COLL-work-scope-registry` (its `shared_path` is the scope registry, not shared artifacts);
`UC-plan-and-hand-off-a-proposal` states only that no shared artifact is required, which stays true.

## 6. Verification & Test Plan

- AC-01: `packages/devkit/tests/integration/package/test_mounted_commands.py` and `test_config_tables.py` without
  `maintenance`; a dist CLI test that `devkit maintenance history list` exits `2` without the harness stand-in.
- AC-02: a dist CLI test that `devkit shared list` exits `2`; `packages/devkit-dist/tests/unit/architecture/test_layering.py`.
- AC-03, AC-04: `packages/devkit-dist/tests/integration/features/distribution/test_config_template.py`,
  `test_local_config.py` and `features/project/test_local_config.py` with leftover-table, template and effective
  configuration cases.
- AC-05: `tests/integration/features/host/test_hooks.py` moved from `host status` to `devkit status` `host_hooks`,
  plus an exit-`2` case.
- AC-06: list-based tests (`test_sync.py`, `test_seeded.py`, `test_builtin_selection.py`, `test_cli_imports.py`,
  `test_cli_contract.py`, `test_output_contract.py`, `test_guide_bundle.py`, `test_playbook_get.py`,
  `e2e/cli/test_snapshots.py`) moved to `status --bundles`; a `devkit list` exit-`2` case.
- AC-07: `test_workspace_safety.py`, `test_hardening.py`, `unit/features/distribution/test_errors.py`,
  `adapters/test_cli.py` moved to `sync --recover`, plus flag-combination and text/JSON output cases.
- AC-08: `packages/devkit-spec/tests/integration/bundles/spec/test_entrypoints_shared_guidance.py`,
  `test_maintained_inventory.py`, the devkit bundle guidance tests; `uv run --frozen devkit sync --check`.
- AC-09: `uv run --frozen devkit rules check --ci`; `packages/devkit/tests/integration/package/test_documented_codes.py`.
- Whole change: `just lint-check`, `just check`, `just test-affected --base 9dbccdb756566d000508749df6564962b830d893`
  (its automatic `mode=full` fallback kept), `just test-dist`, `uv run --frozen devkit sync --check`,
  `uv run --frozen devkit rules check`.
