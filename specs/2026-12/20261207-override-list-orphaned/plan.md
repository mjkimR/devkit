---
id: PLAN-override-list-orphaned
spec: SPEC-override-list-orphaned
---

# Technical Plan: `SPEC-override-list-orphaned` Mark orphaned overrides in override list

## 1. Constitution & Invariant Review

None. The change adds one field to a published JSON result; `ARCH-08-1-agent-output` allows additive fields, and the
existing fields keep their meaning. No architecture MUST changes, no feature edge is added (everything stays in the
`distribution` feature of `devkit-dist`), and nothing imports `devkit_agt` or the MCP SDK.

## 2. Architecture Overview & Impact

- `models/results.py` `OverrideStatus`: gains `orphaned: bool = False`; `to_dict()` adds `"orphaned"` after
  `drift_detected`.
- `usecases/override_commands.py` `override_statuses`: computes the orphaned set with
  `services/installation/overrides.py` `orphaned_overrides(bundles, receipt.overrides,
  skip=unusable_bundles(installed).keys())`, the call `usecases/sync.py` `_orphaned_notices` makes for the warning, so
  the list and the warning cannot disagree (AC-01 to AC-03). `deployed_drift` keeps reading `drift_detected` only.
- `cli/overrides.py` `override list`: unchanged; it serializes `to_dict()` inside the JSON-only boundary.

Decisions:

- Field name `orphaned`, a boolean present on every entry (`true` or `false`), not `current_upstream: null`: an agent
  branches on one key without reading a digest, and the digests stay in the receipt as today.
- Text form: none. `override list` is JSON-only (spec assumption 1), so the field is the marker.

Living Spec impact:

| Document | Change | Owner of the statement |
| --- | --- | --- |
| `CAP-DIST-workspace-ownership` §3 Reconciliation | The kept-record bullet adds that `override list` reports `orphaned: true` for it, by the warning's rule. | capability (behavior) |
| `DOMAIN-override-lifecycle` | Removed-asset row names `OVERRIDE_ORPHANED` and the marker; closing paragraph names `OVERRIDE_ORPHANED` beside `ORPHAN_LEFT` as a warning about records. | domain (relationship map), restating the capability |
| distribution reference | `override list` row lists `orphaned`. | reference (fields) |

Design and operations: unaffected; no `docs/designs/` or `docs/operations/` document describes `override list`
fields (`devkit docs search "override list"`).

## 3. Error Handling & Edge Cases

- No receipt: the list is empty, as today.
- A bundle whose package fails to load: not orphaned (skip set), matching the warning.
- A deselected bundle or narrowed preset: the installed bundle still ships the asset, so `installed_asset` finds it
  and the entry is not orphaned.

## 4. Verification & Test Plan

- `packages/devkit-dist/tests/integration/features/distribution/test_override_orphaned.py`: CLI `override list`
  assertions for AC-01 (dropped asset), AC-02 (uninstalled bundle) and AC-03 (deployed, deselected, unloadable).
- Existing `override list` contract tests (`test_cli_contract.py`) updated only for the added key.
- `uv run devkit rules check --ci --base d1aee369c`, lint and type checks, `just test-affected --base d1aee369c`,
  `just test-dist`, `uv run devkit sync --check`. AC-04 by the reconcile check against the diff.
