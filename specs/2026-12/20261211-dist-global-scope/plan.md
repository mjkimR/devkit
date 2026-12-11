---
id: PLAN-dist-global-scope
spec: SPEC-dist-global-scope
---

# Technical Plan: `SPEC-dist-global-scope` User-Global Asset Synchronization Scope in devkit-dist

## 1. Constitution & Invariant Review

- **Accepted decision**: `ADR-dist-global-scope-root` decides the grammar, the isolated root, the home-relative
  transaction root and the skipped workspace steps; this plan implements it without a new ADR. It applies
  `ADR-prune-dist-cli-surface` (one route per question: `--global` on four commands, no command group).
- **Agent-facing invocation**: `ADR-keep-uv-run-as-the-agent-facing-devkit-invocation` keeps `uv run devkit` for
  workspace advisories; global advisories use the bare `devkit ... --global` form (D1), because a project
  environment is not the global installation's environment. This narrows the ADR to workspace output without
  changing its decision; the capability states the global form as its own rule.
- **Architecture**: `ARCH-05-4-distribution-components` principles 3-5 (transactions, ownership, projections) are
  reused at another root; the new principle 6 records that reuse. The work stays inside the `distribution` feature
  of `devkit_dist` (`.devkit/architecture.toml` gains no feature edge); `packages/devkit/` is untouched, and every
  module constant it imports keeps its name and value.
- **Capabilities**: `CAP-DIST-sync-and-transactions` (receipt path base sentence), `CAP-DIST-workspace-ownership`
  (section 2 lead), `CAP-DIST-agent-projections` (lead and host configuration boundary) and `CAP-DIST-manifest-spec`
  (new key) change as `PROP-dist-global-scope-target` drafts; no existing rule's meaning changes for a workspace.
  The new capability CAP-DIST-global-scope (planned, written by this work) owns the global contract.
- **Standalone distribution**: `just test-dist` must keep passing without devkit-agt; nothing here imports
  `devkit_agt`.

## 2. Architecture Overview & Impact

| Component | Change |
| --- | --- |
| `distribution/models/settings.py` | `GLOBAL_DIRS`: the D3 map beside `NATIVE_DIRS` |
| `distribution/models/layout.py` (new) | `Layout`: one installation's state directory, destinations, owned prefixes and metadata; `WORKSPACE_LAYOUT`, `GLOBAL_LAYOUT` |
| `distribution/repositories/home.py` (new) | `user_home()`: the one home lookup (`Path.home()`), the seam the test plugin replaces |
| `services/installation/workspace.py` | `directory_at`, `owned_path`, `owned_prefix` take `layout` (default workspace); `linked_components` lists every symlinked component of a set of paths |
| `services/installation/transaction.py` | `project_lock`, `pending_journal`, `require_no_journal`, `recover_locked`, `apply_changes`, `require_writable`, `prune_empty_parents` take `layout` |
| `services/installation/receipt.py` | `read_receipt(..., layout=)` validates against the layout's owned prefixes and receipt path |
| `services/installation/inventory.py` | `desired_inventory(..., layout=, citation_root=, constitution=)`: managed root and destination map from the layout, absolute contract citation, no constitution |
| `services/bundles/manifest.py` | `Asset.global_eligible`; the key is valid only on `skill` and `subagent`, boolean |
| `services/installation/global_scope.py` (new) | global configuration read and edit, eligibility check, overlap read, downgrade comparison, advisory command rewriting |
| `usecases/sync.py` | `_plan_managed_files`, `read_deployed`, `_record_deployed`, `stray_managed_files` take `layout`; workspace sync adds the overlap notice |
| `usecases/status.py` | workspace status adds the overlap notice; `_files_status` takes `layout` |
| `usecases/global_sync.py` (new) | global sync, recover, status and listing |
| `usecases/commands.py` | `SyncGlobal`, `AddGlobal`, `RemoveGlobal`, `InspectGlobal`, `ListGlobal`, `RecoverGlobal` |
| `cli/selection.py` | `--global` on `sync`, `add`, `remove`, `status`; refusals |
| `models/errors.py` | `GlobalAssetIneligibleError`, `GlobalSkillOverlapNotice`, `GlobalBundleDowngradeNotice` |
| `tests/support/distsupport/global_home.py` (new) | pytest plugin isolating `user_home()` per test |
| root `pyproject.toml`, `packages/devkit-dist/pyproject.toml`, `scripts/module.sh`, `scripts/dist_only.sh` | load the plugin with `-p`; the scripts prepend its directory to `PYTHONPATH`. Deviation from D9 ("the only `pyproject.toml` change"): a direct `pytest packages/devkit-dist/...` run takes the package's own configuration, so its `addopts` loads the plugin too; the package configuration already has the plugin's directory on its `pythonpath` |
| `tests/e2e/smoke.sh` | global section in the dist-only consumer with a fixture content wheel |

No new dependency.

## 3. Component & Interface Design

```text
devkit sync --global [--check | --recover | --dry-run] [--agent <name>]... [--no-agents]
                     [--preset <bundle[:preset]>]... [--no-save] [--format text|json]
devkit add --global [--dry-run] <bundle[:preset]>...
devkit remove --global [--dry-run] <bundle>...
devkit status --global [--bundles]
--global with --workspace-root, sync --global --locked      -> ARGUMENT_INVALID (exit 2), nothing written
```

```python
# devkit_dist.features.distribution.models.layout
@dataclass(frozen=True)
class Layout:
    state: str                                   # ".devkit" | ".config/devkit"
    native_dirs: Mapping[str, tuple[str, str]]   # agent -> (skill dir, subagent dir)
    extra_metadata: frozenset[str] = frozenset() # workspace: AGENTS.md, .devkit/.gitignore, seen-bundles
    receipt / config / managed / transient / journal / lock / deployed: str   # "<state>/..." properties
    owned_prefixes: tuple[str, ...]              # "<managed>/" and every native dir with "/"
    metadata: frozenset[str]                     # paths a receipt can never own
WORKSPACE_LAYOUT = Layout(".devkit", NATIVE_DIRS, ...)   # equals today's OWNED_PREFIXES and METADATA
GLOBAL_LAYOUT = Layout(".config/devkit", GLOBAL_DIRS)

# devkit_dist.features.distribution.repositories.home
def user_home() -> Path: ...                     # Path.home(); callers use home.user_home()

# devkit_dist.features.distribution.usecases.global_sync
def sync_global(home, installed, *, agents=None, presets=None, deselect=(), dry_run=False, check=False,
                save=None) -> SyncResult
def recover_global(home) -> int
def global_status(home, installed) -> GlobalStatus        # ProjectStatus fields kept by AC-13
def global_listing(home, installed) -> ProjectListing
```

Global sync flow: refuse symlinked state or host directories (pre-lock, so the lock never writes through a link) →
lock (`shared` for `--dry-run`/`--check`; no lock and no directory when the state directory is absent) → no
pending journal → read the global `config.toml` (or the edit `add`/`remove` renders) and the receipt
(`check_disk=False`) → selection = `[presets]` of the file, the receipt's deployed bundles without a usable package,
and the run's `--preset`/`--agent` layers, minus deselections; never `auto_select` → eligibility check over every
asset each selected preset deploys → desired inventory at the global layout → refuse every symlinked component of
the recorded, desired and deployed paths at once → plan owned files (`_plan_managed_files` at the global layout) →
conflicts as `SYNC_CONFLICT` with discard-only fixes → receipt, configuration edit and deployed record → apply
through the journal, or return the plan for `--dry-run`/`--check`. Every advisory raised or returned is rewritten so
each `uv run devkit <verb>` it names reads `devkit <verb> --global` (`globalize`).

Overlap (workspace sync after planning, workspace status after reading): read
`<home>/.config/devkit/installation.json` with `read_receipt(home, check_disk=False, layout=GLOBAL_LAYOUT)`; any
`RECEIPT_INVALID` or `WORKSPACE_UNSAFE` yields nothing. Pairs (workspace prefix → global prefixes):
`.claude/skills/` → `.claude/skills/`; `.agents/skills/` → `.agents/skills/`, `.gemini/config/skills/`. The skill ID
is the path component after the prefix.

## 4. Storage & State Management

| Fact | Format and identity | Owner |
| --- | --- | --- |
| Global state directory | `<home>/.config/devkit/` with `config.toml`, `installation.json`, `managed/<bundle>/`, `transient/{lock,sync-journal.json,deployed.json}` | CAP-DIST-global-scope (planned) |
| Global receipt | the workspace receipt schema 1; `files` and asset `paths` relative to the home directory | `CAP-DIST-sync-and-transactions` (path base), CAP-DIST-global-scope (planned) |
| Global destinations | the D3 table, relative to the home directory | CAP-DIST-global-scope (planned) |
| `global_eligible` | optional boolean asset key, default `false`, valid on `skill` and `subagent` | `CAP-DIST-manifest-spec` |
| Codes | `GLOBAL_ASSET_INELIGIBLE` (error, exit 2), `GLOBAL_SKILL_OVERLAP` and `GLOBAL_BUNDLE_DOWNGRADE` (NOTICE) | CAP-DIST-global-scope (planned); reference `docs/development/reference/distribution.md` |

No migration: a workspace receipt, journal and deployed record keep their format and paths.

## 5. Error Handling & Edge Cases

- `GLOBAL_ASSET_INELIGIBLE` (`SelectionError` subclass, `input_error`, exit 2): one `[DETAIL]` per
  `<bundle>:<asset>` with its reason (`kind instruction`, `seeded document`, `no global_eligible`, `context
  prerequisite`); raised in planning, so the configuration edit (part of the transaction) is never written.
- Symlinks: `WORKSPACE_UNSAFE` with every linked component in `target_files`, raised before the lock and before
  planning writes; a missing component ends the walk of its path.
- Edited global files: `SYNC_CONFLICT` with fix "Restore or delete <files>, then run `devkit sync --global`".
- `--recover` and `TRANSACTION_PENDING`: the journal path in the message is the global one; the fix is
  `devkit sync --global --recover`.
- Home not a directory: `ARGUMENT_INVALID`. A home that is itself a workspace root: accepted; collisions are
  `SYNC_CONFLICT` by ownership.
- Downgrade: versions compare as `X.Y.Z` integer tuples (the manifest's `version` format); an unparsable one
  compares as no downgrade.
- `ASSET_UNPROJECTED` at global scope names the global `config.toml` for narrowing `agents`.

## 6. Verification & Test Plan

| AC | Evidence |
| --- | --- |
| AC-01, AC-04, AC-06, AC-07, AC-08, AC-09, AC-10, AC-12, AC-13 | `packages/devkit-dist/tests/integration/features/distribution/test_global_scope.py` (CLI runner with an isolated home) |
| AC-02 | `test_global_scope.py` CLI refusal cases |
| AC-03, AC-05 | `test_global_scope.py` refusal cases with byte comparison of `config.toml` |
| AC-11 | `packages/devkit-dist/tests/integration/features/distribution/test_global_overlap.py` |
| AC-14 | `packages/devkit-dist/tests/integration/features/distribution/test_bundle_validation.py` additions |
| AC-15 | `packages/devkit-dist/tests/unit/features/distribution/test_layout.py` (workspace layout equals today's constants), the plugin's own test, existing suites, `just test-affected`, `just test-dist` |
| AC-16 | `tests/e2e/smoke.sh` global section (`just smoke`; CI runs it) |

Commands before the final report: `just lint-check`, `just check`, `just test-affected` (its `mode=full` fallback
kept), `just test-dist`, `uv run devkit rules check`, `uv run devkit sync --check`; `bash -n tests/e2e/smoke.sh`
and a local `just smoke` run when the environment allows. The manual host-discovery check (D11) uses a fixture
bundle (no shipped bundle sets `global_eligible` on this base) in a scratch home and records what each host lists.

## 7. Responsibility Impact

| Responsibility | IDs / destination | Action |
| --- | --- | --- |
| Domain | `DOMAIN-bundle-selection-and-installation` | add the "Installation scope" relationship row |
| Design | Unaffected: `DESIGN-distribution-file-directory-replacement` describes the replacement mechanism, which runs unchanged at another root | reconcile confirms no mechanism text changed |
| Operations | `OPS-distribution-sync` | add the routing row for `WORKSPACE_UNSAFE`/`SYNC_CONFLICT` at a global destination |
| Glossary | `docs/steering/glossary.md` | add **User-global scope** |
| Reference | `docs/development/reference/distribution.md`, `guides/INSTALL_GUIDE.md`, `packages/devkit-dist/README.md` | flags, state directory, key, codes; short install section |
