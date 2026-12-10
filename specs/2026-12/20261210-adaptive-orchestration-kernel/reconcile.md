---
reconcile_id: REC-adaptive-orchestration-kernel
status: resolved
targets:
  - file: README.md
    resolution: modified
  - file: docs/_archive/capabilities/delivery/CAP-DLV-adaptive-assignments.md
    resolution: modified
  - file: docs/_archive/operations/OPS-assignment-attention-routing.md
    resolution: modified
  - file: docs/_archive/usecases/delivery/UC-import-third-party-agent-assets.md
    resolution: modified
  - file: docs/architecture/ARCH-05-1-containers.md
    resolution: modified
  - file: docs/architecture/ARCH-05-2-components.md
    resolution: modified
  - file: docs/architecture/ARCH-07-deployment.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-kernel.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-document-lookup.md
    resolution: modified
  - file: docs/decisions/2026-11/20261106-skill-local-swarm-roles.md
    resolution: modified
  - file: docs/decisions/2026-11/20261106-worktree-isolated-parallel-workers.md
    resolution: modified
  - file: docs/decisions/2026-11/20261110-adaptive-assignment-commands.md
    resolution: modified
  - file: docs/decisions/2026-11/20261110-adaptive-assignment-ledger-storage.md
    resolution: modified
  - file: docs/decisions/2026-11/20261110-adaptive-dev-distribution.md
    resolution: modified
  - file: docs/decisions/2026-11/20261110-adaptive-requires-document-system.md
    resolution: modified
  - file: docs/decisions/2026-11/20261110-reject-adaptive-lifecycle-hooks.md
    resolution: modified
  - file: docs/decisions/2026-11/20261113-coordinator-led-adaptive-delegation.md
    resolution: modified
  - file: docs/decisions/2026-12/20261210-adaptive-check-tiers.md
    resolution: modified
  - file: docs/decisions/2026-12/20261210-adaptive-extension-points.md
    resolution: modified
  - file: docs/decisions/2026-12/20261210-adaptive-kernel-recast.md
    resolution: modified
  - file: docs/decisions/2026-12/20261210-cli-leaf-pruning.md
    resolution: modified
  - file: docs/designs/delivery/DESIGN-adaptive-extension-schema/design.md
    resolution: modified
  - file: docs/development/reference/README.md
    resolution: modified
  - file: docs/development/reference/adaptive.md
    resolution: modified
  - file: docs/steering/glossary.md
    resolution: modified
  - file: docs/usecases/delivery/UC-advance-an-idea.md
    resolution: modified
  - file: docs/usecases/delivery/UC-extend-adaptive-development.md
    resolution: modified
  - file: guides/INSTALL_GUIDE.md
    resolution: modified
  - file: guides/install/bundle-recommendations.md
    resolution: modified
  - file: packages/devkit-adaptive/README.md
    resolution: modified
related_designs: [DESIGN-adaptive-extension-schema]
related_operations: [OPS-assignment-attention-routing]
formal_docs:
  domain: "none: no docs/domain document names adaptive development, assignments, extensions, boundary records or current context (rg adaptive over docs/domain finds none); the glossary terms Adaptive extension, Task tier, Batch tier and Adaptive-dev current context carry the vocabulary"
---

# Reconciliation: `SPEC-adaptive-orchestration-kernel`

## Contract comparison

The targets follow `PROP-adaptive-orchestration-kernel-target` and the diff `917cb03bd..HEAD`.

- `CAP-DLV-adaptive-kernel` (new, `status: active`): 19 rules for `devkit adaptive extensions|plan|boundary|context`
  match `features/{extensions,plan,boundary,context}/` and `base/errors.py`; its code table lists the 14 `ADAPTIVE_*`
  codes (`test_documented_codes.py`). Resolver decisions made in code are stated: a duplicate gate name or a reused
  kernel role ID is `ADAPTIVE_EXTENSION_CONFLICT`, a disabled role also leaves gate role lists, disabling a kernel role
  is `ADAPTIVE_EXTENSION_INVALID`. Review fixes are reflected: a non-hexadecimal `Source:` is
  `ADAPTIVE_CONTEXT_INVALID` (rule 16), `plan --task` warns `ADAPTIVE_BOUNDARY_VIOLATION` when HEAD left the recorded
  HEAD (rule 7), a deleted document file counts as a document (rule 9), scope normalizes lexically (rule 15).
- `CAP-DLV-adaptive-development`: rewritten in place by the `target-docs.md` rule drafts; each `Replaces` draft
  (Kernel selection, Assignment brief, Kernel roles, Current context record, Batch recovery, Batch current-state
  documents) is written under its draft name and the replaced rule is deleted; the removed rules are gone and the
  unchanged rules keep their IDs. Kernel text boundary cites `test_adaptive_dev_kernel.py`.
- `CAP-DOCS-document-lookup`: new rule **Entrypoint owner query**; `devkit docs list --file` selects owners through
  `EntrypointOwnersUseCase.select` and the kernel batch plan through `execute` (`test_owners.py`).
- `UC-extend-adaptive-development` (new, active) and `UC-advance-an-idea` follow the kernel flow with extensions and
  codes; `DESIGN-adaptive-extension-schema` (new, active) owns schema 1 fields, merge and conflict keys, the check
  environment, the changed-path file and the boundary record format (ASCII JSON, literal scope prefixes).

## Removed paths and replacements

- `docs/capabilities/delivery/CAP-DLV-adaptive-assignments.md` → `docs/_archive/capabilities/delivery/` (retired; its
  boundary rules are replaced by `CAP-DLV-adaptive-kernel` rules 10-15, the ledger has no replacement).
- `docs/operations/OPS-assignment-attention-routing.md` → `docs/_archive/operations/` (retired with the ledger; the
  boundary and context codes carry their remediation in advisory output).
- `docs/usecases/delivery/UC-import-third-party-agent-assets.md` → `docs/_archive/usecases/delivery/` (the import skill
  and conversion playbook were removed).
- Every inbound citation of a retired or replaced rule ID was repaired (`devkit rules check` passes with
  `RULE-document-reference`).

## Architecture, decisions and support files

- `ARCH-05-1-containers`, `ARCH-05-2-components`, `ARCH-07-deployment` name the four kernel features, their edges and public modules
  (`.devkit/architecture.toml`), and the removed assignment ledger and assets.
- `ADR-adaptive-kernel-recast`, `ADR-adaptive-extension-points`, `ADR-adaptive-check-tiers` (promoted by the handoff)
  cite written rule IDs.
- Wholly superseded (`status: superseded`, `superseded_by: ADR-adaptive-kernel-recast`, earlier partial lines
  removed): `ADR-skill-local-swarm-roles`, `ADR-adaptive-assignment-commands`, `ADR-adaptive-assignment-ledger-storage`.
- Superseded in part (a "Superseded in part" line naming the new ADR): `ADR-adaptive-dev-distribution` (its preset
  clause now points to the superseding ADR), `ADR-adaptive-requires-document-system`,
  `ADR-coordinator-led-adaptive-delegation`, `ADR-cli-leaf-pruning`.
- Citation repairs only: `ADR-worktree-isolated-parallel-workers` (replaced rule IDs) and
  `ADR-reject-adaptive-lifecycle-hooks` (the dispatch-boundary commands now owned by `CAP-DLV-adaptive-kernel`).
- `docs/development/reference/adaptive.md` and its README index line, `README.md`, `packages/devkit-adaptive/README.md`,
  `guides/INSTALL_GUIDE.md` and `guides/install/bundle-recommendations.md` restate the four command groups and the
  `core`-only preset.
- `docs/steering/glossary.md`: **Adaptive extension**, **Task tier**, **Batch tier**; **Adaptive-dev current context**
  gains the fixed headings and `Source:` line.

## Planned direction

- `CAP-DLV-adaptive-kernel`, `DESIGN-adaptive-extension-schema`, `UC-extend-adaptive-development`: delivered;
  `status: planned` set to `active`. No `[planned]` rule remains in a target document that this change delivers.

## Design, domain and operations

- Design: `DESIGN-adaptive-extension-schema` created (formats only; behavior in `CAP-DLV-adaptive-kernel`). Its
  `entrypoints` name `features/boundary/`, `features/extensions/` and `features/plan/`; `UC-extend-adaptive-development`
  gains `features/extensions/` and `features/plan/` (`spec-entrypoints`); the other documents already name their doorways.
- Operations: `OPS-assignment-attention-routing` retired; no new operations document.
- Domain: see `formal_docs`.

## Deferred work and source feedback

- Not reflected here: `CAP-HARN-agent-guidance` (rule on subagent types) still names "adaptive-dev's builder role" as
  its example of a child holding commit authority; that role was removed. The capability restates the authoring
  bundle's `skill-authoring` playbook reference (`roles.md`), whose text and test assert the same example; editing a
  bundle asset of another bundle is outside this unit's write authority, so both are reported to the Host as one
  follow-up (replace the example, for instance with a domain role on its own subagent); recorded as
  `FB-builder-role-example-after-kernel-recast`.
- No other deferred work. Not in scope and reported to the Host: `just smoke` fails before the adaptive line at its
  foundation-only stage (`'contract' not found in markers` under `--strict-markers` in `packages/devkit-core`),
  unchanged from `main` (`FB-smoke-foundation-stage-contract-marker`).
