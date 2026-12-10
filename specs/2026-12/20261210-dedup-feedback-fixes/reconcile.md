---
reconcile_id: REC-dedup-feedback-fixes
status: resolved
targets:
  - file: docs/capabilities/distribution/CAP-DIST-workspace-ownership.md
    resolution: modified
  - file: docs/domain/distribution/DOMAIN-override-lifecycle.md
    resolution: modified
  - file: docs/development/reference/distribution.md
    resolution: modified
  - file: docs/capabilities/governance/CAP-GOV-spec-rules.md
    resolution: modified
related_domains: [DOMAIN-override-lifecycle]
formal_docs:
  design: "none: DESIGN-distribution-file-directory-replacement covers file/directory replacement during sync, not override records or notices; no design document mentions overrides"
  operations: "none: OPS-distribution-sync routes no override or orphaned-override warning; the warning keeps its code, level and --strict-only exit change"
---

# Reconcile: `SPEC-dedup-feedback-fixes`

## Living Spec changes

- `CAP-DIST-workspace-ownership` §3 Reconciliation: the `OVERRIDE_ORPHANED` bullet now covers records no installed
  bundle ships an asset for at the recorded path (gone, or moved as a kind change from instruction to playbook does),
  the moved entry's message suffix `(<old kind> <old path> is now <new kind> <new path>)`, that sync never moves
  override files and re-points a record only when override files exist at the asset's current path, and that a
  same-path kind change keeps the override applying with the new kind recorded, deployed or not. The `override remove`
  bullet covers a moved record (every file under the recorded path, other project files included); the
  `override diff`/`accept` refusal names the moved case. Matches `moved`, `orphaned_overrides` and `orphaned_advisory`
  in `services/installation/overrides.py`, `_carried_overrides` in `usecases/sync.py` and `_removed_asset_source`,
  `accept_override` and `override_statuses` in `usecases/override_commands.py`; tests: `test_override_orphaned.py`.
- `DOMAIN-override-lifecycle`: the removed-asset row now includes an asset moved to another kind and path, and the
  closing paragraph says the warning names records with no asset at the recorded path.
- `docs/development/reference/distribution.md`: the `OVERRIDE_ORPHANED` row's condition and message field.
- `CAP-GOV-spec-rules`: summary and steering are no longer listed among the rules whose judgment lives in
  `docs:living-spec-writing`; a sentence names them as rules whose own guide holds their judgment, matching
  `document_summary.py` and `steering_documents.py` (no `related`).
- Root `README.md` (not a Living Spec document): the repository map names the human bundle usage guides under
  `guides/bundles/`.
- No `[planned]` rule or `status: planned` document in the targets concerns this change; none was touched.
- No use case changes: no `docs/usecases/` document describes override orphan reporting or rule explain RELATED
  output. No glossary term was introduced.

## Formal documents

- Domain: `DOMAIN-override-lifecycle` modified (above).
- Design and operations: unaffected (frontmatter reasons).

## Entrypoints

`devkit spec entrypoints derive` offered the whole `features/distribution/` directory, tests, `README.md` and the two
rule use cases. `CAP-DIST-workspace-ownership` already lists `usecases/sync.py`, the doorway of the change, and
`CAP-GOV-spec-rules` already declares `devkit_docs/features/governance/`, which holds both rule use cases; the other
candidates are a broad shared directory, tests or a non-code file. Nothing was written.

## Source feedback

- `FB-sync-silent-on-override-of-rekinded-asset`: resolved by AC-01 to AC-04; disposition appended.
- `FB-summary-steering-rules-related-points-back`: resolved by AC-05; disposition appended.
- `FB-readme-guides-description-omits-human-guides`: resolved by AC-06; disposition appended.

## Deferred work

None.
