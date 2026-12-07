---
reconcile_id: REC-sync-orphan-override-notice
status: resolved
targets:
  - file: docs/capabilities/distribution/CAP-DIST-workspace-ownership.md
    resolution: modified
  - file: docs/development/reference/distribution.md
    resolution: modified
formal_docs:
  design: "none: no design document covers override tracking or sync notices; the change adds one advisory built from existing receipt records"
  domain: "none: DOMAIN-override-lifecycle stays true but omits the new code; outside this unit's write scope, handed off as FB-override-lifecycle-domain-omits-orphaned-warning"
  operations: "none: no operations document routes override or sync warnings; the notice changes no exit code except under --strict"
---

# Reconcile: `SPEC-sync-orphan-override-notice`

## Living Spec changes

- `CAP-DIST-workspace-ownership` §3 Reconciliation: a new bullet states that every sync (`--dry-run`, `--check`,
  `--locked`, and the syncs of the selection and override commands) reports kept records of assets no installed
  bundle ships in one `OVERRIDE_ORPHANED` warning, its message, `[TARGET]` (both sorted by bundle, then asset), `[FIX]`
  and `[DETAIL]` fields, the
  `--strict`-only exit change, and the three exclusions (asset only not deployed, bundle failing to load, override
  files no sync recorded). Matches `commit_locked` in `usecases/sync.py` and `orphaned_advisory` in
  `services/installation/overrides.py`; tests: `test_override_orphaned.py`.
- `docs/development/reference/distribution.md` Sync output and notices: new `OVERRIDE_ORPHANED` row (`WARNING`,
  `OverrideOrphanedNotice`, when, fields), matching `models/errors.py`.
- `CAP-DIST-sync-and-transactions`: unaffected; it defers every notice code to the reference table and states that
  warnings fail a sync only under `--strict`, which holds.
- No `[planned]` rule or `status: planned` document in the two targets concerns this change; none was touched.
- No use case changes: no `docs/usecases/` document describes the override or sync flows this warning joins
  (`devkit docs search "override"`). No glossary term was introduced ("Project override" exists).

## Formal documents

- Domain: `DOMAIN-override-lifecycle` (row "Asset removed or renamed upstream, or bundle not installed") stays
  accurate but its update trigger asks for the new code. `docs/domain/` was denied by the payload; the change is
  handed off as `FB-override-lifecycle-domain-omits-orphaned-warning` (open, this unit's `feedback/`).
- Design and operations: unaffected (frontmatter reasons).

## Entrypoints

`CAP-DIST-workspace-ownership` already lists `usecases/sync.py`, the doorway of this change; the derivation's other
candidates (the whole `features/distribution/` directory and `packages/devkit-dist/tests/`) are broad shared directories
or tests, rejected by `spec-entrypoints`; nothing was written.

## Source feedback

- `FB-sync-silent-on-override-of-removed-asset`: resolved. The implementation reports the orphaned override at sync
  time with a stable code and `[FIX]` `uv run devkit override list`, verified by `test_override_orphaned.py` (AC-01 to
  AC-06) and the `SPEC-generic-subagents` AC-08 move test now asserting the notice; disposition appended to the feedback file.

## Deferred work

- `FB-override-lifecycle-domain-omits-orphaned-warning`: the domain map row and closing paragraph (outside scope).
