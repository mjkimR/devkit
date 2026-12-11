---
reconcile_id: REC-staged-rules-ignored-receipt
status: resolved
targets:
  - file: docs/capabilities/governance/CAP-GOV-evaluation-lifecycle.md
    resolution: modified
  - file: docs/capabilities/gate/CAP-GATE-commit-gates.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-in-repo-bundles.md
    resolution: modified
formal_docs:
  design: "none: the change alters where a materialized rules snapshot takes an ignored receipt from; searched docs/designs for snapshot and materializ: the three matches (DESIGN-spec-wave-execution, DESIGN-adaptive-extension-schema, DESIGN-distribution-file-directory-replacement) describe other snapshots and none the rules engine's"
  domain: "none: no domain entity, term or invariant changes; the receipt keeps its schema and meaning"
  operations: "none: no deployment, runtime service, schedule or operational procedure changes; commit hooks and CI commands are unchanged"
---

# Reconcile: `SPEC-staged-rules-ignored-receipt`

## Targets

- `CAP-GOV-evaluation-lifecycle` §6 "Materialized": the ignored-local-files bullet names the receipt exception; the
  receipt bullet states that a snapshot holding no receipt takes the working tree's receipt when Git lists it as
  untracked and ignored against the index a `--staged` snapshot was taken from (Git's own index for `--ci`), copying
  its content, through a symlink only when the link resolves to a regular file inside the work tree, and that a
  tracked or untracked, non-ignored receipt is never borrowed. The managed-copies bullet qualifies the load-failure
  fix ("commit the receipt": the sync alone repairs an ignored one) and says the supplied ignored receipt pins the
  rule code like a committed one. Source: `supply_ignored_receipt` in
  `packages/devkit/src/devkit_agt/features/rules/repositories/workspace/snapshot.py`, called by
  `RunProjectRulesUseCase` after `materialize_snapshot`.
- `CAP-GATE-commit-gates` `rules-check`: the snapshot's receipt is a Git-ignored one from the working tree when the
  project ignores it; the details stay owned by `CAP-GOV-evaluation-lifecycle`.
- `CAP-DIST-in-repo-bundles` snapshot paragraph: managed copies are checked against the working tree's receipt when
  the project Git-ignores it; the "stage the receipt" obligation notes that an ignored receipt needs the sync only.

Code-adjacent statements: the module docstrings of `snapshot.py`, `usecases/project.py` (`RunProjectRulesUseCase`)
and `repositories/discovery.py` state the same source.

## Design, domain and operations

- Architecture: searched `docs/architecture/` for `snapshot`, `materializ`, `installation.json` and `receipt`;
  `ARCH-05-2-components`, `ARCH-05-4-distribution-components`, `ARCH-06-runtime-view` and `ARCH-07-deployment`
  describe receipt ownership and sync and state nothing about where a snapshot gate reads the receipt. The fix adds
  an import of `devkit_dist.features.project.models.receipt.RECEIPT_PATH` to the rules feature, which already imports
  `devkit_dist.features.project` (`require_git_toplevel`, `receipt` reader); no feature edge or layer changes.
- `CAP-DIST-workspace-ownership` documents the receipt as Git-tracked; unchanged: the fix makes an ignored receipt
  usable without recommending it.
- `docs/development/reference/rules.md` and `gate.md` describe `--staged` and `rules-check` without naming where the
  receipt comes from; unaffected.
- Entrypoints: `CAP-GOV-evaluation-lifecycle` lists `usecases/project.py`; no entrypoint changes.

## Planned direction

The targets hold no `[planned]` rule this change delivers and no `status: planned` frontmatter; nothing changed.

## Deferred work and source feedback

The `RULES_LOAD_FAILED` fix text (`SYNC_FIX`: "Run `uv run devkit sync` and commit the receipt") still names a
commit an ignored-receipt project cannot make; changing the code message is outside this bugfix and is recorded as
feedback at `collect-feedback`.

No source feedback (FB IDs). Non-goals (the in-place condition, a fallback for other ignored `.devkit/` files) are
excluded scope, not deferred work.
