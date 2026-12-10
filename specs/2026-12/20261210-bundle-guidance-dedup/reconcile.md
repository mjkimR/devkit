---
reconcile_id: REC-bundle-guidance-dedup
status: resolved
targets:
  - file: docs/architecture/ARCH-05-2-components.md
    resolution: modified
  - file: docs/architecture/ARCH-08-2-resource-taxonomy.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-uiux-improvement.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-content-packages.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-workspace-ownership.md
    resolution: modified
  - file: docs/decisions/README.md
    resolution: modified
  - file: docs/development/reference/distribution.md
    resolution: modified
formal_docs:
  design: "none: the change moves guidance text between bundle assets and shortens two rendered lines; no DESIGN document describes the guidance block renderer or bundle asset placement."
  domain: "none: no domain term is introduced or renamed; asset kinds, bundles and playbooks keep their existing meaning."
  operations: "none: no operational procedure, routing or recovery path changes; sync, playbook retrieval and rules checks run as before."
---

# Reconciliation: `SPEC-bundle-guidance-dedup`

## Impact by acceptance criterion

- **AC-01** (devkit and harness): `docs/development/reference/distribution.md` §4 lists the devkit bundle as two
  instructions and the `content-snapshot` playbook, with the generated `devkit-playbook` entry skill; the asset table
  drops `resource-kinds` and gives `in-repo-bundle` the kind choice. `CAP-DIST-content-packages` names the playbook in
  the devkit row. Outside `docs/`, `guides/install/existing-repository.md` now runs
  `devkit playbook get devkit/content-snapshot` and `guides/install/new-repository.md` states that the base
  installation projects the generated `devkit-playbook` skill.
- **AC-02** (guidance block): `CAP-DIST-workspace-ownership` rule 6 states the rendered content (context line naming
  only bundles with context sources plus "other installed bundles need no load", one managed-files line, then
  fragments; no installed-bundle inventory) and the no-load wording; the `ARCH-08-2-resource-taxonomy`
  `host-guidance-block` sketch matches. `CAP-HARN-agent-guidance` states no rendered line; its rule 3 ("Managed files
  are read-only") still matches and is unchanged.
- **AC-03** (spec bundle): bundle text only. The behavior stated in `CAP-DLV-delivery-workflows` §4.8 and
  `CAP-DLV-delivery-roles` (Tier B, approvals) is about rules, not file placement, and stays accurate.
  `UC-drive-development-to-integration` and `docs/development/ci-cd.md` name `just test-affected` as this
  repository's own selector, which remains true; `ARCH-04-delivery-strategy` names this repository's installed sweep
  and stays true.
- **AC-04** (docs bundle): bundle text only. `CAP-GOV-spec-rules` describes the rules' `related` declarations, which
  are unchanged, and `living-spec-writing` still states the authoring essence for summaries and steering; it stays.
  `packages/devkit-docs/README.md` restates the archive path formula, which `living-spec-writing` still owns
  unchanged. This repository's `docs/decisions/README.md` now points to `decision-writing` for supersession, like the
  seed it came from.
- **AC-05** (maintenance sweep): bundle text only; `CAP-DLV-maintenance-sweep` states no checklist bullet that changed.
- **AC-06** (starter, app-uiux-improve): `CAP-DLV-uiux-improvement` rule 1 says the bundle ships no human usage guide,
  §4 places the guide at `guides/bundles/app-uiux-improve.md`, and its selection sentence says the root block does not
  name the bundle. `ARCH-05-2-components` places the guide under `guides/bundles/`. The
  `CAP-DIST-sync-and-transactions` receipt example names the real starter bundle, so its asset is now the
  `review-flow` playbook; the `CAP-DIST-manifest-spec` examples describe hypothetical bundles and stay.
- **AC-07**: verification only.

## Removed and replaced paths

| Removed | Replacement |
| --- | --- |
| `packages/devkit-dist/src/devkit_dist/bundles/devkit/bundle/instructions/content-snapshot.md` | `.../devkit/bundle/playbooks/content-snapshot/SKILL.md` |
| `packages/devkit-dist/src/devkit_dist/bundles/devkit/bundle/instructions/resource-kinds.md` | "Choosing an asset kind" section of `.../devkit/bundle/instructions/in-repo-bundle.md` |
| `packages/devkit-starter/src/devkit_starter/bundle/skills/review/SKILL.md` | none: the `review-flow` playbook carries the contract |
| `packages/devkit-catalog/src/devkit_catalog/app_uiux_improve/bundle/README.md` | `guides/bundles/app-uiux-improve.md` |

Link check: `rg "bundle/README|instructions/content-snapshot|instructions/resource-kinds|skills/review/SKILL"` outside
`specs/` and history (`docs/decisions/2026-*`, `docs/materials/`) finds only the hypothetical `CAP-DIST-manifest-spec`
examples; `devkit rules check` reports no broken link.

## Entrypoints

No capability lists a changed bundle text file as an entrypoint; the changed sources are guidance assets and one
renderer (`guidance_block.py`), already owned through `CAP-DIST-workspace-ownership`'s existing package entrypoints.
No entrypoint is added.

## Deferred work and source feedback

No source feedback. Follow-ups reported to the Host, not deferred scope: a sync notice for an override whose asset
changes kind (the engine drops it silently), the root `README.md` description of `guides/`, and the remaining
`related` tuples of `RULE-document-summary` and `RULE-steering-documents`.
