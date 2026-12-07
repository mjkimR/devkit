---
id: PLAN-sync-orphan-override-notice
spec: SPEC-sync-orphan-override-notice
---

# Technical Plan: `SPEC-sync-orphan-override-notice` Sync notice for overrides of removed assets

## 1. Constitution & Invariant Review

None. The notice follows `ARCH-08-1-agent-output` and `CAP-ADV-agent-advisory-protocol`: a `WARNING`-level
`AdvisoryError` under `notices`, a stable `UPPER_SNAKE` code, exit `0` unless `--strict`. It keeps every rule of
`CAP-DIST-workspace-ownership` §3: the kept record, its files and `override list` stay as they are. No feature edge
changes: everything lives in the `distribution` feature of `devkit-dist`, which imports neither `devkit_agt` nor the
MCP SDK.

## 2. Architecture Overview & Impact

- Target area: `packages/devkit-dist/src/devkit_dist/features/distribution/` (models, services, usecases).
- `commit_locked` in `usecases/sync.py` already computes the override records the new receipt carries
  (`_carried_overrides`): records of deployed assets plus kept records of assets not deployed. After that step it
  adds one `OVERRIDE_ORPHANED` warning for the carried records whose asset no installed bundle ships. Every caller of
  `commit_locked` gets it: `devkit sync` with `--dry-run`, `--check` and `--locked`, the selection commands, and the
  syncs `override create|remove|accept` run (their `notices`).
- Detection reuses the lookup of `override_statuses` (`override list`): one helper in
  `services/installation/overrides.py` resolves a record's installed bundle and asset, and both the listing (its
  `current_upstream_sha256` is `None` exactly then) and the sync use it.

### Decisions (by: worker, inside the agreed intent)

1. **Code `OVERRIDE_ORPHANED`, level `WARNING`**: it sits beside `OVERRIDE_DRIFT`, `OVERRIDE_RETAINED` and
   `OVERRIDE_SYNC_DEFERRED`, and the user must decide something (move or drop the override), which is the
   `WARNING` meaning in `models/errors.py`. A warning leaves the exit code alone except under `--strict`.
2. **`sync --check` reports it**: the notice comes from planning, which a dry run shares, so `--check` and
   `--check --strict` carry it with no extra path; the agreed intent names `--check`.
3. **Deselected-bundle overrides do not count**: an override of an asset its installed bundle still ships applies
   again when the asset is selected again (`OVERRIDE_RETAINED`, `CAP-DIST-workspace-ownership` §3), so it is not
   orphaned. Orphaned means the record's bundle is not installed or no longer has the asset: exactly the records
   `override list` computes no current upstream digest for. Selection status does not change the answer.
4. **Bundles that cannot be loaded are skipped**: an installed package whose bundle fails to load is absent from the
   usable list, yet its assets may still exist; its `BUNDLE_PACKAGE_INVALID` warning names it already.
5. **Only receipt records**: override files no sync ever recorded are not scanned (spec Non-Goal 1); the receipt is
   the evidence `override list` and `override remove` act on.
6. **One notice for all**: like `OVERRIDE_DRIFT`, one advisory lists every orphaned override, sorted by bundle and
   asset, so the stderr output stays one block.

## 3. Component & Interface Design

```python
# models/errors.py
class OverrideOrphanedNotice(SyncNotice):
    code = "OVERRIDE_ORPHANED"
    level = Level.WARNING
    fix = devkit_command("override list")          # "uv run devkit override list"

# services/installation/overrides.py
def installed_asset(bundles: Mapping[str, Bundle], bundle: str, asset: str) -> tuple[Bundle, Asset] | None: ...
def orphaned_overrides(
    bundles: Mapping[str, Bundle], overrides: Mapping[str, Mapping[str, OverrideRecord]], *, skip: Collection[str] = ()
) -> list[tuple[str, str, OverrideRecord]]: ...
def orphaned_advisory(
    orphans: Sequence[tuple[str, str, OverrideRecord]], installed: Collection[str]
) -> OverrideOrphanedNotice: ...
```

Advisory fields: message `overrides no longer apply, no installed bundle ships their assets: <bundle>:<asset>, ...`;
`target_files` the override path of each record (`.devkit/overrides/<bundle>/<record source>`, the skill directory
for a skill, as `override remove` deletes it); `fix` `uv run devkit override list`; `what_to_report` the decision to
move each override to the asset's current bundle (`override create`) or drop it (`override remove` while its bundle
is installed, else delete its files); one `[DETAIL]` per orphan whose bundle is in `installed`, its
`uv run devkit override remove <bundle>:<asset>` (that command needs the bundle installed). The text renderer prints
`[WARN]`, `[ACTION] CONTINUE`, `[TARGET]`, `[FIX]`, `[REPORT]` and `[DETAIL]` lines from these fields.

## 4. Error Handling & Edge Cases

- A carried record at a bundle root names no override directory; `_carried_overrides` never keeps one, so every
  orphan has a record source.
- After `override remove <bundle>:<asset>` deletes the files, the sync it runs drops the record, so its own notices
  hold no `OVERRIDE_ORPHANED` (AC-05).
- `override_drift = "block"` refuses only drift of deployed assets; an orphan has none, so it never blocks.

## 5. Living Spec impact

- `CAP-DIST-workspace-ownership` §3 Reconciliation: add the sync warning for kept records of removed assets.
- `docs/development/reference/distribution.md` (Sync output and notices table): add the `OVERRIDE_ORPHANED` row.
- `CAP-DIST-sync-and-transactions`: unaffected; it defers every notice code to the reference table.
- `DOMAIN-override-lifecycle`: its "Asset removed or renamed upstream" row stays true but omits the new warning, and
  its update trigger names a new override code. The file is outside this unit's write scope; reported to the Host as
  follow-up in `reconcile.md`.
- Design and operations: no design or operations document covers override reporting (`devkit docs search
  "override"`); unaffected.

## 6. Verification & Test Plan

- New `packages/devkit-dist/tests/integration/features/distribution/test_override_orphaned.py`: AC-01 to AC-06
  through `sync_project`, `remove_override`, `devkit remove` and the CLI (`sync --check`, `--strict`,
  `--format json`).
- `test_subagent_move.py`: the AC-08 move asserts the sync notice beside `override list`.
- Checks: `just lint-check`, `just check`,
  `just test-affected --base 6ca272282` (with its `mode=full` fallback), `just test-dist`,
  `uv run devkit rules check --ci --base 6ca272282`, `uv run devkit sync --check`.
