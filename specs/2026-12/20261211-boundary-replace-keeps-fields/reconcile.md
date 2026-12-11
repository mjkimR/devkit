---
reconcile_id: REC-boundary-replace-keeps-fields
status: resolved
targets:
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-kernel.md
    resolution: modified
  - file: docs/designs/delivery/DESIGN-adaptive-extension-schema/design.md
    resolution: modified
  - file: docs/development/reference/adaptive.md
    resolution: modified
related_designs: [DESIGN-adaptive-extension-schema]
formal_docs:
  domain: "none: the change alters which arguments a boundary replace takes from the existing record and adds no domain entity, term or invariant; no docs/domain document names boundary records or snapshot"
  operations: "none: no deployment, runtime service, schedule or operational procedure changes; boundary records stay transient files under the common Git directory"
---

# Reconcile: `SPEC-boundary-replace-keeps-fields`

## Targets

- `CAP-DLV-adaptive-kernel`: new rule `boundary-replace` (a replace with a readable record keeps the unrestated
  worktree, scope and commit authority and the dirty-at-assignment digests, records the HEAD of the resulting
  worktree and a new timestamp; `--scope` required only when no record is kept) and new rule
  `corrupt-record-replace` (an unparseable record is written from the arguments with an
  `ADAPTIVE_BOUNDARY_RECORD_INVALID` warning that no field was kept), appended as rules 21 and 22 so no rule number
  shifts. The `boundary snapshot` command row shows `[--scope <entry>...] [--commit|--no-commit]` with `--scope`
  required unless a record is kept; the `ADAPTIVE_BOUNDARY_RECORD_INVALID` code row names the replace. Rule
  `boundary-snapshot` is unchanged. The new tests carry `CAP-DLV-adaptive-kernel#boundary-replace` and
  `CAP-DLV-adaptive-kernel#corrupt-record-replace` contract markers.
- `DESIGN-adaptive-extension-schema` "Boundary record": the `Lifetime` row states what a replace keeps and rewrites;
  the `dirty_at_assign` row says it holds the paths dirty at the first snapshot, kept by a replace also when
  `--worktree` names another worktree. The record format and schemas are unchanged.
- `docs/development/reference/adaptive.md`: usage example of a HEAD-only replace; `--scope`, `--commit`/`--no-commit`,
  `--worktree` and `--replace` flag rows; the `ADAPTIVE_BOUNDARY_RECORD_INVALID` code row names the replace.

Agent guidance outside `docs/`: the adaptive-dev bundle `references/delegation.md` merge sentence now reads
`uv run devkit adaptive boundary snapshot --task <id> --replace`, pinned by
`tests/integration/bundles/test_adaptive_dev_kernel.py`. The adaptive-dev guidance that names `boundary snapshot`
before dispatch, the `--replace` narrowing on `ADAPTIVE_SCOPE_OVERLAP` and the new snapshot for a repair stays valid
unchanged.

## Design, domain and operations

- Design: `DESIGN-adaptive-extension-schema` owns the boundary record format; updated as listed. Its entrypoints
  already cover `features/boundary/`.
- Other documents: `UC-advance-an-idea`, `CAP-DLV-adaptive-development` and `ADR-adaptive-check-tiers` name a
  snapshot before dispatch or a new snapshot for a repair and never what a replace keeps; unaffected.
- Architecture: no feature, edge or public module is added; `snapshot.py` imports `devkit_dist.base.invocation`,
  which the boundary feature already uses in `usecases/workspace.py` (`devkit rules check` passes the layering rules).
- Entrypoints: `CAP-DLV-adaptive-kernel` already lists `packages/devkit-adaptive/src/devkit_adaptive/features/boundary/`;
  no entrypoint changes.

## Planned direction

The targets hold no `[planned]` rule and no `status: planned` frontmatter; nothing to deliver or keep.

## Deferred work and source feedback

No source feedback. Non-goals (record format, audit, check, list and clear, merge automation) are excluded scope, not
deferred work.
