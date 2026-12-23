---
reconcile_id: REC-unify-development-installation
status: resolved
targets:
  - file: docs/README.md
    resolution: modified
  - file: docs/_archive/operations/OPS-assignment-attention-routing.md
    resolution: modified
  - file: docs/architecture/ARCH-01-introduction-and-goals.md
    resolution: modified
  - file: docs/architecture/ARCH-04-1-ecosystem-boundaries.md
    resolution: modified
  - file: docs/architecture/ARCH-04-2-delivery-policy.md
    resolution: modified
  - file: docs/architecture/ARCH-04-delivery-strategy.md
    resolution: modified
  - file: docs/architecture/ARCH-05-1-containers.md
    resolution: modified
  - file: docs/architecture/ARCH-05-2-components.md
    resolution: modified
  - file: docs/architecture/ARCH-05-3-command-plugins.md
    resolution: modified
  - file: docs/architecture/ARCH-07-deployment.md
    resolution: modified
  - file: docs/architecture/assets/devkit-components.svg
    resolution: modified
  - file: docs/capabilities/README.md
    resolution: modified
  - file: docs/capabilities/collaboration/CAP-COLL-work-scope-registry.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-kernel.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-backlog-and-milestones.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-deep-research.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-delivery-roles.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-maintenance-sweep.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-pilot-debrief.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-project-policy.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-proposal-acceptance.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-proposal-authoring.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-proposal-handoff.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-proposal-planning.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-sdd-baseline-adoption.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-spec-bundles.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-workflow-envelopes.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-workflow-orchestration.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-agent-projections.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-content-packages.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-context-and-playbooks.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-docs-bundle.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-document-lookup.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-document-search.md
    resolution: modified
  - file: docs/capabilities/governance/CAP-GOV-spec-rules.md
    resolution: modified
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
    resolution: modified
  - file: docs/capabilities/harness/CAP-HARN-command-mount.md
    resolution: modified
  - file: docs/capabilities/integration/CAP-INT-mcp-services.md
    resolution: modified
  - file: docs/capabilities/traceability/CAP-TRACE-code-entrypoints.md
    resolution: modified
  - file: docs/capabilities/worktree/CAP-WT-task-worktrees.md
    resolution: modified
  - file: docs/decisions/2026-12/20261223-paired-development-installation.md
    resolution: modified
  - file: docs/designs/delivery/DESIGN-adaptive-extension-schema/design.md
    resolution: modified
  - file: docs/designs/delivery/DESIGN-proposal-handoff/design.md
    resolution: modified
  - file: docs/designs/delivery/DESIGN-spec-wave-execution/design.md
    resolution: modified
  - file: docs/designs/delivery/DESIGN-workflow-stage-evaluation/design.md
    resolution: modified
  - file: docs/development/ci-cd.md
    resolution: modified
  - file: docs/development/reference/README.md
    resolution: modified
  - file: docs/development/reference/adaptive.md
    resolution: modified
  - file: docs/development/reference/distribution.md
    resolution: modified
  - file: docs/development/reference/docs.md
    resolution: modified
  - file: docs/development/reference/spec.md
    resolution: modified
  - file: docs/domain/delivery/DOMAIN-feedback-lifecycle.md
    resolution: modified
  - file: docs/domain/distribution/DOMAIN-bundle-selection-and-installation.md
    resolution: modified
  - file: docs/operations/OPS-distribution-sync.md
    resolution: modified
  - file: docs/operations/OPS-spec-wave-recovery.md
    resolution: modified
  - file: docs/usecases/collaboration/UC-run-parallel-work-safely.md
    resolution: modified
  - file: docs/usecases/delivery/UC-adopt-sdd-from-adaptive-development.md
    resolution: modified
  - file: docs/usecases/delivery/UC-advance-an-idea.md
    resolution: modified
  - file: docs/usecases/delivery/UC-drive-development-to-integration.md
    resolution: modified
  - file: docs/usecases/delivery/UC-extend-adaptive-development.md
    resolution: modified
  - file: docs/usecases/delivery/UC-plan-and-hand-off-a-proposal.md
    resolution: modified
  - file: docs/usecases/delivery/UC-route-development-intent.md
    resolution: modified
  - file: docs/usecases/governance/UC-keep-the-living-spec-consistent.md
    resolution: modified
  - file: docs/usecases/harness/UC-adopt-in-an-existing-repository.md
    resolution: modified
related_designs: [DESIGN-adaptive-extension-schema, DESIGN-proposal-handoff, DESIGN-spec-wave-execution, DESIGN-workflow-stage-evaluation]
related_domains: [DOMAIN-bundle-selection-and-installation, DOMAIN-feedback-lifecycle]
related_operations: [OPS-distribution-sync, OPS-spec-wave-recovery]
---

# Paired development installation

The development wheel owns both existing Python roots. Its metadata and bundle manifest are the source
for the package diagrams, policy owners, provider attribution, managed paths and installation references.
The former release inventory stays sealed. No public command, checkpoint, approach, task evidence or
workflow ID moved. The compatibility version label still reads devkit-spec. The optional search chain
retains the API exercised by the model loader and isolated consumer smoke.

## Behavior and authority

- `CAP-DLV-adaptive-development` retains the Kernel selection, Independent installation and One name IDs.
  The installation is independent of projects using only the lower layers. The two entries ship together.
  `CAP-DIST-agent-projections` retains Bundle role files with the kernel placement exception.
- `CAP-HARN-agent-guidance` covers the common pointer and selected context. `CAP-DLV-delivery-roles`
  and `CAP-DLV-delivery-workflows` keep the existing SDD stages, probes and returns.
  The resolver and active-task evidence in `CAP-DIST-sync-and-transactions` were checked against
  default-switch tests. Neutral backlog ownership and Adaptive decision guidance remain intact.
- `ADR-paired-development-installation` now cites delivered rule IDs. The handoff supplied the partial
  supersession pointers. The overlay rule and its contract marker now use
  `CAP-DOCS-document-lookup#planning-status-overlay`. Other provider rule IDs remain stable.
  No planned capability rule or planned document in these targets became live.

## Source comparisons

- Design. `DESIGN-adaptive-extension-schema` follows the extension resolver's five kernel files under
  development/adaptive/roles. The override test distinguishes the two implementers. The other designs
  keep their handoff, wave and stage mechanisms and point to the relocated sources.
- Domain. `DOMAIN-bundle-selection-and-installation` distinguishes installed providers from selected
  entries using the presets and receipt. Deselection and reinstall tests retain project-owned work.
  `DOMAIN-feedback-lifecycle` follows relocated guidance with unchanged statuses.
- Operations. `OPS-distribution-sync` routes changed effective workflow bindings, conflicts, interrupted
  transactions, failed verification and surviving host projections to the adoption guide and existing
  advisories. Consumer rehearsals use representative legacy wheels and real sync, override and recovery
  operations. `OPS-spec-wave-recovery` and the archived assignment reference receive path repairs only.
- Entrypoints. Existing doorway files follow the two modules and the shared bundle. The old distribution
  paths no longer exist. Broad package, test, guide and configuration paths on the cutover task would add
  unrelated ownership, so only source-specific paths are retained. No formal document or artifact was
  removed. No backlog deferral remains.
