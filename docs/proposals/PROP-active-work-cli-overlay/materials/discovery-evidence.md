# Active-work discovery evidence

Derived at the Planning head 9259404f0 (content of base 6862c59bb).

## Existing extension pattern

- `devkit_docs.features.documents.usecases.browse` loads `devkit.docs.status_overlay` (`OVERLAY_GROUP`, `_overlays`)
  through `call_extensions`, isolates each failing extension as `DOCS_OVERLAY_FAILED` and accepts only
  `{document ID: {field: text}}` with text values (`CAP-DOCS-document-lookup` section 3.6). The shape cannot carry a
  1:N list of work items without encoding it into a text field, and `devkit docs show` (evidence feature) never
  loads it.
- devkit-spec registers `spec = devkit_spec.features.proposals.services.planning:planning_overlay`, which reads
  `planning_branches` (`devkit_spec.features.policy.repositories.branches`): local `refs/heads/plan-*` and fetched
  `refs/remotes/*/plan-*`, the local ref winning; devkit fetches nothing.

## Reusable devkit-spec discovery

`devkit_spec.features.scope` already observes activities across branches for `devkit spec scope collect`
(`CAP-COLL-work-scope-registry`):

- `services.inventory.refs` lists local and fetched `plan-*`/`dev-*` refs with their tip SHAs; `worktrees` lists
  linked worktrees.
- `services.observation.identify` maps a ref to its unit (`docs/proposals/PROP-<slug>` or the exact
  `specs/<YYYY-MM>/<date>-<slug>` bundle) through the `devkitUnit` branch marker or exact slug matching, and reads its
  frontmatter at the tip; `declarations` reads the declared scope through a pinned-tree reader.
- `services.declarations.from_proposal` takes the proposal's `target-docs.md` `targets` (a `waived` target excluded);
  `from_spec` takes `reconcile.md` targets, else `target-docs.md` targets. Both yield `ScopeSet.docs` as
  workspace-relative paths with their source.
- `repositories.collection_git.git` runs bounded Git reads under a `Deadline`, without prompts or locks.

Feature edges (`.devkit/architecture.toml`): `scope` already depends on `proposals`, `policy` and
`devkit_docs.features.documents`. A provider placed in `proposals` that used `scope` would add the edge
`proposals -> scope`, a cycle; a provider in `scope` needs no new edge. In devkit-docs, `evidence` depends on
`documents`, so a contract defined in `documents` serves both `list` and `show` without a cycle.

## Matching inputs measured on the base

| Proposal | Living Spec documents its body references (`devkit docs refs`) | Explicit document files in `boundaries.owns` |
| --- | --- | --- |
| `PROP-active-work-cli-overlay` | 7 | 4 |
| `SPEC-opt-in-contract-evidence` | 13 | 2 |
| `PROP-decouple-planned-rule-markers` | 15 | 4 |
| `SPEC-living-spec-status-unification` | 10 | 7 |
| `SPEC-external-evidence-source-scoping` | 6 | 3 |
| `PROP-living-spec-guidance-cleanup` | 19 | 8 |

Every referenced document of `PROP-decouple-planned-rule-markers`, `SPEC-opt-in-contract-evidence` and 18 of 19 of
`PROP-living-spec-guidance-cleanup` lie under a directory prefix of their `boundaries.owns` (`docs/capabilities/`,
`docs/decisions/`), so prefix matching would mark every capability, and body references name context documents
(ADRs, architecture) the work does not change. Exact file entries and declared targets are the precise signal.

## Branches at the Planning head

Six local activity refs exist, all `plan-*` (the six milestone proposals); no `dev-*` ref and no fetched activity
ref. No `dev-opt-in-contract-evidence` or `dev-decouple-planned-rule-markers` branch exists, so neither sibling has
handed off.
