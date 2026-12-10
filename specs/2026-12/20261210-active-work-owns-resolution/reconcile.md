---
reconcile_id: REC-active-work-owns-resolution
status: resolved
targets:
  - file: docs/capabilities/delivery/CAP-DLV-proposal-planning.md
    resolution: modified
formal_docs:
  design: "none: the change restates an owns resolution order inside one provider function; no design document describes the active-work mapping mechanism"
  domain: "none: no domain term, entity or invariant is introduced or renamed; boundaries.owns and via=owns keep their meaning"
  operations: "none: no command, flag, output format, persisted file, environment or runbook changes; the provider output schema is unchanged"
---

# [REC-active-work-owns-resolution] Reconcile active-work-owns-resolution

## Living Spec changes

- `CAP-DLV-proposal-planning#active-proposals` (rule 19): replaced "each file entry under `docs/` of its
  `boundaries.owns`" with the resolution the provider now implements: an entry resolves in the order
  `RULE-proposal-boundaries` uses (repository root, the proposal's namespace docs root, `docs/`, then a capability area
  under the namespace's and the global `capabilities/`) to its first existing path in the source's tree; a directory or
  a path outside `docs/` contributes nothing. Agreement with the diff: `_owned` in
  `packages/devkit-spec/src/devkit_spec/features/scope/services/active_work.py` tries exactly those prefixes in that
  order against the work's own tree (checkout path or pinned branch tree), and `_proposal_paths` keeps the
  targets-first de-duplication. Evidence: `test_owns_entries_resolve_like_proposal_boundaries` and
  `test_sources_are_the_checkout_and_local_activity_branches`.
- Entrypoints: `active_work.py` is already an entrypoint of `CAP-DLV-proposal-planning`; no change.
- `RULE-proposal-boundaries` guide and the proposal template are unchanged: the provider now follows them.
- Planned direction: `CAP-DLV-proposal-planning` carries no `[planned]` rule this change delivers.

## Source feedback

- `FB-active-work-drops-docs-root-relative-owns`: resolved, Disposition appended (verified by the regression test, the
  code review `review-01`/`reverify-01` and `just test-affected`).

## Deferred work

- `ADR-blockers-overlay` section 5 still lists the docs-root-relative owns limit as a risk. The ADR was outside this
  unit's write scope; the wording repair is tracked as `FB-blockers-overlay-owns-risk-stale` (restart after
  integration; acceptance: the risk line is removed and `devkit rules check` passes on the ADR).
