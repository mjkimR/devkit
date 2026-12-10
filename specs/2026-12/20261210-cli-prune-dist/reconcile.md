---
reconcile_id: REC-cli-prune-dist
status: resolved
targets:
  - file: README.md
    resolution: modified
  - file: docs/_archive/capabilities/collaboration/CAP-COLL-shared-artifacts.md
    resolution: modified
  - file: docs/_archive/capabilities/delivery/CAP-DLV-maintenance-history.md
    resolution: modified
  - file: docs/_archive/usecases/governance/UC-find-the-latest-maintenance-run.md
    resolution: modified
  - file: docs/_archive/usecases/governance/UC-record-a-maintenance-run.md
    resolution: modified
  - file: docs/architecture/ARCH-05-1-containers.md
    resolution: modified
  - file: docs/architecture/ARCH-05-2-components.md
    resolution: modified
  - file: docs/architecture/ARCH-05-3-command-plugins.md
    resolution: modified
  - file: docs/architecture/ARCH-06-runtime-view.md
    resolution: modified
  - file: docs/capabilities/advisory/CAP-ADV-agent-advisory-protocol.md
    resolution: modified
  - file: docs/capabilities/collaboration/CAP-COLL-shared-artifacts.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-backlog-and-milestones.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-drift-reconciliation.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-maintenance-history.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-performance-pass.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-review-refactor.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-test-management.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-weekly-report.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-content-packages.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-context-and-playbooks.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-workspace-ownership.md
    resolution: modified
  - file: docs/capabilities/host/CAP-HOST-lifecycle-observation.md
    resolution: modified
  - file: docs/capabilities/viewer/CAP-VIEW-repository-viewer.md
    resolution: modified
  - file: docs/capabilities/worktree/CAP-WT-task-worktrees.md
    resolution: modified
  - file: docs/decisions/2026-11/20261102-mcp-runtime-and-shared-artifacts.md
    resolution: modified
  - file: docs/decisions/2026-11/20261104-history-branch-publication.md
    resolution: modified
  - file: docs/decisions/2026-11/20261104-inspected-state-identity.md
    resolution: modified
  - file: docs/decisions/2026-11/20261104-opt-in-maintenance-history.md
    resolution: modified
  - file: docs/decisions/2026-11/20261111-remove-unused-cli-options-without-shims.md
    resolution: modified
  - file: docs/decisions/2026-11/20261116-internal-repository-viewer.md
    resolution: modified
  - file: docs/decisions/2026-12/20261207-remove-mcp-surface.md
    resolution: modified
  - file: docs/decisions/2026-12/20261210-prune-dist-cli-surface.md
    resolution: modified
  - file: docs/development/reference/README.md
    resolution: modified
  - file: docs/development/reference/distribution.md
    resolution: modified
  - file: docs/development/reference/host.md
    resolution: modified
  - file: docs/development/reference/maintenance-history.md
    resolution: modified
  - file: docs/development/reference/shared.md
    resolution: modified
  - file: docs/operations/OPS-host-hook-dispatch-routing.md
    resolution: modified
  - file: docs/steering/glossary.md
    resolution: modified
  - file: docs/usecases/governance/UC-find-the-latest-maintenance-run.md
    resolution: modified
  - file: docs/usecases/governance/UC-record-a-maintenance-run.md
    resolution: modified
  - file: guides/INSTALL_GUIDE.md
    resolution: modified
  - file: guides/install/bundle-recommendations.md
    resolution: modified
  - file: guides/install/existing-repository.md
    resolution: modified
  - file: packages/devkit-catalog/README.md
    resolution: modified
  - file: packages/devkit-dist/README.md
    resolution: modified
  - file: packages/devkit/README.md
    resolution: modified
related_operations: [OPS-host-hook-dispatch-routing]
formal_docs:
  design: "none: no docs/designs document names devkit list, devkit recover, devkit host status, the shared store or maintenance history (rg over docs/designs finds none)"
  domain: "none: no docs/domain document owns a maintenance run or shared artifact concept; the glossary terms were removed or re-pointed in place"
---

# Reconcile: `SPEC-cli-prune-dist`

## Living Spec reflection

- **Retired** (moved to `docs/_archive/`, `status: retired`, IDs still resolve, dead `entrypoints:` dropped):
  `CAP-DLV-maintenance-history`, `CAP-COLL-shared-artifacts`, `UC-record-a-maintenance-run` and
  `UC-find-the-latest-maintenance-run`. No live document cites them; the four maintenance capabilities lost their
  "Optional maintenance history" sections, which held only the retired rule and its citations, and
  `CAP-DLV-backlog-and-milestones` its shared proposal-review clause.
- **Decision**: `ADR-prune-dist-cli-surface` (new, accepted) supersedes `ADR-opt-in-maintenance-history`,
  `ADR-history-branch-publication` and `ADR-inspected-state-identity` (now `status: superseded`), and in part
  `ADR-mcp-runtime-and-shared-artifacts`, `ADR-remove-mcp-surface`, `ADR-internal-repository-viewer` and
  `ADR-remove-unused-cli-options-without-shims`; each earlier ADR gained only its matching pointer line. Its
  Negative / Risks records the lost pre-dispatch handler check (review-01 finding 2).
- **Rewritten in place** to current behavior: `CAP-DIST-sync-and-transactions` (Recovery is `devkit sync --recover`,
  never automatic; `status --bundles`; the "Deprecated configuration tables" section owns `CONFIG_TABLE_DEPRECATED`;
  no `[shared] adapter`, no reserved `[maintenance]`), `CAP-DIST-workspace-ownership` (reserved harness tables),
  `CAP-HOST-lifecycle-observation` (host hooks reported by `devkit status`, without loading handlers),
  `CAP-WT-task-worktrees`, `CAP-VIEW-repository-viewer`, `CAP-DIST-content-packages`,
  `CAP-DIST-context-and-playbooks`, `CAP-ADV-agent-advisory-protocol`, the four architecture documents and
  `OPS-host-hook-dispatch-routing`. No numbered rule of a live capability changed its name.
- **Codes and formats** (owner by `living-spec-writing`): `CONFIG_TABLE_DEPRECATED` is stated in
  `CAP-DIST-sync-and-transactions` and tabled in `docs/development/reference/distribution.md`; the
  `[RECOVER: files=<n>]` sentinel, `{"recovered_files": <n>}` and the `--recover` and `--bundles` flags in the same
  two documents. The removed `HISTORY_*` and `SHARED_*` codes left with their deleted references.
- **Development references**: `maintenance-history.md` and `shared.md` deleted with their code; `README.md`,
  `host.md` (the `HOST_HOOK_DISPATCH_FAILED` action matches the reworded fix) and `distribution.md` rewritten.
- **Glossary**: Shared artifact, Playbook run and Run record removed. Publication destination (owner
  `CAP-DLV-weekly-report`) and Source SHA (owner `CAP-DLV-proposal-acceptance`) stay because live documents use them;
  this deviates from the plan's "remove the terms" row (review-01 finding 3).
- **Guides and READMEs**: `guides/INSTALL_GUIDE.md` (upgrade line for the removed commands and the leftover tables),
  `guides/install/existing-repository.md`, `guides/install/bundle-recommendations.md`, root `README.md` (scope
  extension), `packages/devkit/README.md` (also its `rules context` sentence, as the payload asked),
  `packages/devkit-dist/README.md` and `packages/devkit-catalog/README.md`.
- **Planned direction**: no target holds a `[planned]` rule or `status: planned` frontmatter about these surfaces;
  nothing to deliver or remove.
- **Design and domain**: see `formal_docs`.

## Entrypoints

`devkit spec entrypoints derive --spec specs/2026-12/20261210-cli-prune-dist` offered only the broad task boundary
prefixes (package roots, `guides`, `README.md`) for every target; none is a doorway file, so no pair was applied. The
retired documents' dead entrypoints were removed by hand with the move; `CAP-HOST-lifecycle-observation` keeps
`features/host/cli.py`, which still holds `devkit host hook`.

## Removed paths and replacements

| Removed | Replacement |
| --- | --- |
| `packages/devkit/src/devkit_agt/features/maintenance_history/`, `devkit maintenance` | none (decision 1) |
| `packages/devkit-dist/src/devkit_dist/features/shared/`, `devkit shared` | none (decision 2) |
| `[maintenance]`, `[shared]` reading and templates | deprecated pass-through with `CONFIG_TABLE_DEPRECATED` |
| `devkit host status` | `devkit status` `host_hooks` and `errors` |
| `devkit list` | `devkit status --bundles` (same payload) |
| `devkit recover` | `devkit sync --recover` |
| `docs/development/reference/maintenance-history.md`, `docs/development/reference/shared.md` | none; rows removed from `docs/development/reference/README.md` |
| `packages/devkit-catalog/tests/integration/bundles/test_maintenance_history.py` | `test_drift_reconciliation_playbook.py` without the history test |

Links to the deleted references remain only in completed specs under `specs/`, history the change does not rewrite.

## Edits outside this unit's scope

- `packages/devkit/README.md` no longer names `devkit rules context`: the Development payload assigned this
  unit the whole README and directed the removal because a sibling unit removes that command (rules feature, outside
  this scope); until that unit lands, the command ships without its README sentence.

- `ADR-opt-in-maintenance-history` Confirmation names the renamed test path; it is a superseded decision body and
  stays as written.
- `CAP-DLV-proposal-planning` and `CAP-DLV-proposal-acceptance` say no shared artifact report is required; still true
  as worded, left unchanged.
