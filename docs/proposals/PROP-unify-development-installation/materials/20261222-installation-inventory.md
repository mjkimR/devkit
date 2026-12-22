# Installation evidence and options

Observed on `cc8a7457fc71403187cd73dbd297de62ece3db6a`, where only proposal status has
changed from the assigned base. The repository selects SDD and leaves Adaptive unselected.
`devkit status --bundles` lists both 0.2.2 distributions. Sync check reported no changes.
The comparison and recommendation below are the planner's own.

| Option | Upfront work | Lasting cost and reversal |
| --- | --- | --- |
| Minimal combined install instructions | Change the guide | Two manifests and opt-out decisions remain. Easy to revert, still permits half installations. |
| Wrapper wheel | Add requirements and a release identity | Three wheel identities and two asset selections. Uninstalling the wrapper leaves the original owners. |
| Paired wheel, one explicit preset | Move both trees and update every consumer | One release owner and routing pointer. Reverse by restoring the old dependency set and selection snapshot. |
| Rename all imports too | Change every import and consumer | Same installation outcome, extra public compatibility break. |

One installation choice rules out the first two. The paired wheel keeps existing import users
and separate lifecycle tests intact. Explicit selection costs one setup command and prevents
a previously ignored or disabled bundle from gaining new powers merely through installation.

## Source and consumer inventory

- `packages/devkit-spec/pyproject.toml:7-58` and `packages/devkit-adaptive/pyproject.toml:7-19`
  supply the dependency union and command groups. Retain one each of `post_finish`,
  `attach_check`, `docs.status_overlay`, `docs.active_work`, `docs.blockers`,
  `config_template` and both named `hygiene` providers under their existing `devkit.*`
  groups. Verify metadata, runtime behavior, absence without the wheel and duplicate paths.
  `packages/devkit-dist/src/devkit_dist/adapters/cli.py:146-163` separates version lookup from display.
- Both manifests declare a document named `roles` containing `implementer.md`.
  `packages/devkit-adaptive/src/devkit_adaptive/features/extensions/models/schema.py:30-53`
  owns the kernel key and relative role path. Keep the project table and domain
  `adaptive/extension.toml` unchanged. Recheck managed and overridden role resolution,
  SDD worker bootstraps, selector guidance and native projections.
- `pyproject.toml:44-113`, `bundles/devkit-catalog/pyproject.toml:20-25`,
  `.devkit/architecture.toml:119-152,189-200`, `scripts/_lib.sh:99-104` and
  `scripts/affected_tests.py:73-81,718-788,967-970` need path and owner changes.
  Keep both import roots declared. Disambiguate same-named tests, including the two
  documented-code suites. Retain fine-grained spec test selection.
- `scripts/releases/install.py:16` selects the SDD closure. Point the supported SDD recipe
  at the pair. `scripts/releases/prepare.py:208-235` detects a new package and rejects retained
  dependencies on a removed one. Regenerate the pending inventory and lock through release
  tooling. Check built-wheel and Git consumption, root examples, smoke scripts and downstream
  development dependencies. Do not publish or edit the previous release inventory.
- `packages/devkit-dist/src/devkit_dist/features/distribution/services/installation/config.py:224-275`
  retains unavailable deployments. `CAP-DIST-sync-and-transactions` covers removal and recovery.
  `CAP-DIST-workspace-ownership` keeps overrides by bundle and path. Use the old tool before
  switching. The receiving runtime cannot infer the old intent from the new manifest.

## Rehearsal fixture for Development

Give both `roles/implementer.md` overrides different local sentences. Require distinct
effective files at `development/roles/implementer.md` and
`development/adaptive/roles/implementer.md` below the override root. Keep the two original
baselines and record fresh upstream baselines for the two new assets. Check both roles
actually use the local sentences and reference the new guidance. Introduce a target edit
and a conflicting opt-out separately. Each rehearsal must identify the conflict with no
change to the live project. Fail a write during sync and fail verification after a successful
sync. Compare the restored lock, config, local overrides, receipt, projections, checkpoint
and Unit digests and run the old runtime's sync check. Repeat with absent optional work.
These are release acceptance tests. Planning inspected sources and existing installed state
only. No new consumer wheel exists at this head.

## Incoming references

The scout covered the Adaptive decision chain, the wheel ownership decision, project policy,
proposal planning, spec bundles, sync, content packages and context. The planner repeated and
extended `devkit docs refs <ID> --direction in -n 0` across the affected contracts, including
the provider decisions by their full ADR IDs. Selected active sources for review follow.

- `CAP-DLV-adaptive-development` receives requirements from `ADR-adaptive-dev-distribution`,
  `ADR-adaptive-development-and-research`, `ADR-adaptive-kernel-recast` and
  `ADR-adaptive-requires-document-system`. Preserve role authority, independently available
  research and baseline controls. `ADR-task-approach` protects dist-only resolution.
- `ADR-package-ownership-and-release-version` feeds `ARCH-05-1-containers`,
  `ARCH-05-2-components`, `CAP-DIST-content-packages` and `CAP-DIST-sync-and-transactions`.
  `ADR-document-system` and `ADR-retire-native-approval-and-moved-ownership-clauses`
  separate documents from SDD. Keep their steering and template boundaries.
- `CAP-DLV-project-policy`, `CAP-DLV-spec-bundles`, `CAP-DLV-proposal-planning` and
  `CAP-DOCS-document-lookup` connect the policy, overlay and blocker providers.
  Review against `ADR-active-work-overlay`, `ADR-blockers-overlay` and `ADR-rule-markers`.
  `CAP-HARN-agent-guidance`, `CAP-DLV-delivery-roles` and
  `CAP-DIST-context-and-playbooks` connect the projected skills and role contracts.
  The blueprint lists all affected current source and evidence owners.
