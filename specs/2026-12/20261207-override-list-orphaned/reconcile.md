---
reconcile_id: REC-override-list-orphaned
status: resolved
targets:
  - file: docs/capabilities/distribution/CAP-DIST-workspace-ownership.md
    resolution: modified
  - file: docs/domain/distribution/DOMAIN-override-lifecycle.md
    resolution: modified
  - file: docs/development/reference/distribution.md
    resolution: modified
related_domains: [DOMAIN-override-lifecycle]
formal_docs:
  design: "none: no design document covers override tracking or the override list result; the change adds one boolean computed by the existing orphaned_overrides lookup"
  operations: "none: no operations document routes override list output or override warnings; no exit code changes"
---

# Reconcile: `SPEC-override-list-orphaned`

## Living Spec changes

- `CAP-DIST-workspace-ownership` §3 Reconciliation: the kept-record bullet now states that every `override list` entry
  carries `orphaned`, `true` exactly for the records the `OVERRIDE_ORPHANED` warning names. Matches
  `override_statuses` in `usecases/override_commands.py` (it calls `orphaned_overrides` with the unusable-bundle skip
  set, as `_orphaned_notices` in `usecases/sync.py` does) and `OverrideStatus.to_dict` in `models/results.py`; tests:
  `test_override_orphaned.py` (AC-01 to AC-03).
- `docs/development/reference/distribution.md` command table: the `override list` row lists `orphaned` among the
  fields. No new code or exit code, so the error-code table is unchanged.
- `CAP-DIST-sync-and-transactions`: unaffected; it names `override list` only as a reader under the project lock,
  which holds.
- No `[planned]` rule or `status: planned` document in the three targets concerns this change; none was touched.
- No use case changes: no `docs/usecases/` document describes the `override list` result (`devkit docs search
  "override list"`). No glossary term was introduced ("Project override" exists; "orphaned" is the field name).

## Formal documents

- Domain: `DOMAIN-override-lifecycle`, row "Asset removed or renamed upstream, or bundle not installed", now names
  the `OVERRIDE_ORPHANED` warning with its `[FIX]` and the `orphaned: true` marker; the closing paragraph names
  `OVERRIDE_ORPHANED` beside `ORPHAN_LEFT` as a warning about records, never files. Source: the capability bullets of
  §3 Reconciliation (sole owner of the behavior); the domain restates them.
- Design and operations: unaffected (frontmatter reasons).

## Entrypoints

The derivation's candidates for `CAP-DIST-workspace-ownership` are the whole `features/distribution/` directory and
`packages/devkit-dist/tests/`: a broad shared directory and tests, rejected by `spec-entrypoints`. The capability
already lists `usecases/sync.py`; nothing was written.

## Source feedback

- `FB-override-list-does-not-mark-orphaned-overrides`: resolved. `override list` entries carry `orphaned`, computed by
  the warning's lookup; verified by `test_override_orphaned.py` CLI tests and the medium code review
  (`envelopes/review-01.yaml`, closed by `envelopes/reverify-01.yaml`). Disposition appended to the feedback file.
- `FB-override-lifecycle-domain-omits-orphaned-warning`: resolved. The row and closing-paragraph edits the feedback
  proposes are in `DOMAIN-override-lifecycle`; verified by the code review (AC-04) and the reconcile check.
  Disposition appended to the feedback file.

## Deferred work

None.
