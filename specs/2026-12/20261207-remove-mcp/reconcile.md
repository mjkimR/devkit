---
reconcile_id: REC-remove-mcp
status: resolved
targets:
  - file: docs/designs/delivery/DESIGN-proposal-handoff/design.md
    resolution: modified
  - file: docs/_archive/capabilities/mcp/CAP-MCP-runtime-registration.md
    resolution: modified
  - file: docs/_archive/operations/OPS-mcp-runtime-refusals.md
    resolution: modified
  - file: docs/architecture/ARCH-01-introduction-and-goals.md
    resolution: modified
  - file: docs/architecture/ARCH-04-1-ecosystem-boundaries.md
    resolution: modified
  - file: docs/architecture/ARCH-05-1-containers.md
    resolution: modified
  - file: docs/architecture/ARCH-05-2-components.md
    resolution: modified
  - file: docs/architecture/ARCH-05-3-command-plugins.md
    resolution: modified
  - file: docs/architecture/ARCH-05-4-distribution-components.md
    resolution: modified
  - file: docs/architecture/ARCH-07-deployment.md
    resolution: modified
  - file: docs/architecture/ARCH-08-1-agent-output.md
    resolution: modified
  - file: docs/capabilities/README.md
    resolution: modified
  - file: docs/capabilities/advisory/CAP-ADV-agent-advisory-protocol.md
    resolution: modified
  - file: docs/capabilities/collaboration/CAP-COLL-shared-artifacts.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-assignments.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-content-packages.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
    resolution: modified
  - file: docs/capabilities/host/CAP-HOST-lifecycle-observation.md
    resolution: modified
  - file: docs/capabilities/integration/CAP-INT-mcp-services.md
    resolution: modified
  - file: docs/capabilities/viewer/CAP-VIEW-repository-viewer.md
    resolution: modified
  - file: docs/capabilities/worktree/CAP-WT-task-worktrees.md
    resolution: modified
  - file: docs/decisions/2026-10/20261022-configuration-language-and-rendering.md
    resolution: modified
  - file: docs/decisions/2026-10/20261022-proposal-acceptance.md
    resolution: modified
  - file: docs/decisions/2026-11/20261102-local-and-pull-request-integration.md
    resolution: modified
  - file: docs/decisions/2026-11/20261102-mcp-runtime-and-shared-artifacts.md
    resolution: modified
  - file: docs/decisions/2026-11/20261102-package-ownership-and-release-version.md
    resolution: modified
  - file: docs/decisions/2026-12/20261207-remove-mcp-surface.md
    resolution: modified
  - file: docs/development/ci-cd.md
    resolution: modified
  - file: docs/development/reference/advisory.md
    resolution: modified
  - file: docs/development/reference/core.md
    resolution: modified
  - file: docs/development/reference/distribution.md
    resolution: modified
  - file: docs/development/reference/host.md
    resolution: modified
  - file: docs/steering/glossary.md
    resolution: modified
  - file: docs/usecases/delivery/UC-drive-development-to-integration.md
    resolution: modified
related_designs: [DESIGN-proposal-handoff]
related_operations: [OPS-mcp-runtime-refusals]
formal_docs:
  domain: "none: no docs/domain document owns an MCP concept; the only glossary MCP mentions were in the Scoped CLI integration row, edited in place"
---

# Reconcile: `SPEC-remove-mcp`

## Living Spec reflection

- **Retired** (moved to `docs/_archive/`, `status: retired`, IDs still resolve): `CAP-MCP-runtime-registration` (its
  dead entrypoints removed) and `OPS-mcp-runtime-refusals` (links to deleted source and the removed
  `host.md#mcp-services` anchor turned into plain text). No live document cites either; `UC-drive-development-to-integration`
  dropped `CAP-MCP-runtime-registration` from its capabilities.
- **Kept with its ID**: `CAP-INT-mcp-services` ("Scoped CLI Integration") still owns the live
  `devkit integration prepare|integrate` contract; only its MCP-only paragraph (optional devkit-mcp runtime,
  unregistered lifecycle tools) is removed. Assumption 3 of `SPEC-remove-mcp` and review-01 finding 1 (waived for the
  Host) record why the agreed rename was not applied.
- **Rewritten in place** to current behavior: `CAP-HOST-lifecycle-observation` (summary; host MCP registration section
  replaced by the presentation-language paragraph it held; registrations entrypoint removed),
  `CAP-DIST-sync-and-transactions` (no `[mcp]` key, no `--registrations-only`, readiness restore order),
  `CAP-WT-task-worktrees` (setup runs only `sync --locked`), `CAP-COLL-shared-artifacts` (CLI only),
  `CAP-DIST-content-packages`, `CAP-ADV-agent-advisory-protocol`, `CAP-DOCS-document-model`,
  `CAP-DLV-adaptive-assignments`, `CAP-VIEW-repository-viewer`, the capability area index, the glossary and every
  architecture document listed in `targets`. No numbered capability rule changed its name, so no rule ID moved.
- **Decision**: `ADR-remove-mcp-surface` (new, accepted) supersedes in part `ADR-mcp-runtime-and-shared-artifacts`,
  `ADR-package-ownership-and-release-version`, `ADR-configuration-language-and-rendering`,
  `ADR-local-and-pull-request-integration` and `ADR-proposal-acceptance`; each earlier ADR gained only its matching
  "Superseded in part by" line.
- **Development references**: removed commands, flags and codes (`devkit mcp`, `--registrations-only`,
  `MCP_*`, `HOST_MCP_*`, `EXTRA_COMMAND_UNAVAILABLE`) are dropped from `docs/development/reference/` tables.
- **Planned direction**: no target holds a `[planned]` rule or `status: planned` frontmatter touching MCP; nothing to
  deliver or remove.
- **Design**: `DESIGN-proposal-handoff` section 5 no longer says the composed handoff calls a `before_registration`
  guard: `native_handoff.py` stopped passing `guard_execution`, so `HandoffProposalUseCase` goes straight to
  `auto_register`. `rg -il 'mcp|guard_execution|registrations-only' docs/designs` finds no other design statement.
- **Domain and operations**: see `formal_docs`; the only operations document, `OPS-mcp-runtime-refusals`, is retired
  because every route it diagnosed is gone.
- **Onboarding separation**: the optional local onboarding the guides kept apart from cloud setup was the MCP
  onboarding; the `CAP-DIST-content-packages` clause, the `guides/INSTALL_GUIDE.md` sentence and the requiring clause
  of `ADR-configuration-language-and-rendering` (now in the partial supersession) are removed.

## Entrypoints

`devkit spec entrypoints derive` offered only the broad task boundary prefixes (package roots, `guides`, `scripts`)
for every target; none is a doorway file, so no pair was applied. The dead entrypoints of
`CAP-MCP-runtime-registration` and the `registrations.py` entrypoint of `CAP-HOST-lifecycle-observation` were removed
by hand with the source deletion.

## Removed paths and replacements

| Removed | Replacement |
| --- | --- |
| `packages/devkit-mcp/` | none (Non-Goal 1) |
| `devkit_core/base/mcp.py`, `devkit_dist/features/shared/mcp.py` | `devkit shared put|get|list` CLI |
| `devkit_dist/features/host/usecases/registrations.py` | `require_project` moved unchanged to `devkit_dist/features/host/services/project.py`; registration has no replacement |
| `devkit_dist/features/project/{repositories,usecases}/invocation.py` | none: every guard was a no-op without an MCP binding (Assumption 4) |
| `guides/install/mcp.md` | upgrade note in `guides/INSTALL_GUIDE.md` step 3 |
| `tests/e2e/smoke_mcp.py` | CLI integration flow in `tests/e2e/smoke_integration.py` |

## AC-09 grep evidence

`rg -n -i 'mcp' --glob '!specs/**' --glob '!docs/materials/**' --glob '!docs/proposals/**' --glob '!handbook/**' --glob '!uv.lock'`
on the final head; every remaining hit falls in one class:

- **Capability ID** `CAP-INT-mcp-services` and its citations (docs, contract markers in tests): kept ID (Assumption 3).
- **ADR ID** `ADR-mcp-runtime-and-shared-artifacts` cited for its in-force shared-artifact and weekly-report clauses
  (`CAP-COLL-shared-artifacts`, `CAP-DLV-weekly-report`).
- **History**: `docs/_archive/` retired documents, earlier ADR bodies, the new ADR and its supersession lines.
- **Generic MCP of other projects** (Non-Goal 6): `devkit-catalog` (`cli-tool` layer and layout rules, guides and
  tests; `command-design` instruction and README), `devkit-adaptive` import guidance, and the documents describing
  them (`CAP-CLI-agent-cli-toolkit`, `CAP-HARN-command-design`, `CAP-DIST-content-packages` command-design row,
  `CAP-DLV-adaptive-development`, `UC-design-command-entrypoints`, `UC-import-third-party-agent-assets`,
  `guides/install/bundle-recommendations.md` command-design row); `CAP-DIST-agent-projections` (Claude Code's own
  MCP instructions withheld from a subagent: host behavior).
- **Upgrade note**: `guides/INSTALL_GUIDE.md` and its pointer in `guides/install/existing-repository.md` tell users
  to remove what an earlier version set up.
- **Release record** (Non-Goal 7): `scripts/releases/pending.json`, the sealed v0.1.6 plan.
- **Absence assertions**: tests for AC-02 to AC-05 that name `mcp` to assert it is gone
  (`test_cli_plugins.py`, `test_local_config.py` x2, `test_sync_reporting.py`, `test_cloud_guidance.py`,
  `test_entrypoints_shared_guidance.py`).

## Deferred work

- **Rename `CAP-INT-mcp-services`** to a name without MCP: needs writes to open feedback records under `specs/` that
  cite the ID (outside this Unit's scope); for the Host.
- **Stale host entries**: nothing removes a `devkit` MCP server entry an earlier sync wrote; the user deletes it
  (Assumption 2, guide note). No migration is built.
- **Generic guard hooks** `start(before_step=...)` and `HandoffProposalUseCase.execute(before_registration=...)` keep
  no production caller after the binding removal (review-01 finding 4); for the separate code-cleanup unit.

## Source feedback

None.
