---
id: PROP-unify-development-installation-target
title: Target Living Spec Structure for PROP-unify-development-installation
status: draft
proposal: PROP-unify-development-installation
created_at: 2026-12-22
targets:
  - file: docs/architecture/ARCH-01-introduction-and-goals.md
  - file: docs/architecture/ARCH-04-1-ecosystem-boundaries.md
  - file: docs/architecture/ARCH-04-2-delivery-policy.md
  - file: docs/architecture/ARCH-04-delivery-strategy.md
  - file: docs/architecture/ARCH-05-1-containers.md
  - file: docs/architecture/ARCH-05-2-components.md
  - file: docs/architecture/ARCH-05-3-command-plugins.md
  - file: docs/architecture/ARCH-07-deployment.md
  - file: docs/architecture/assets/devkit-components.svg
  - file: docs/capabilities/README.md
  - file: docs/capabilities/collaboration/CAP-COLL-work-scope-registry.md
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-kernel.md
  - file: docs/capabilities/delivery/CAP-DLV-backlog-and-milestones.md
  - file: docs/capabilities/delivery/CAP-DLV-deep-research.md
  - file: docs/capabilities/delivery/CAP-DLV-delivery-roles.md
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
  - file: docs/capabilities/delivery/CAP-DLV-maintenance-sweep.md
  - file: docs/capabilities/delivery/CAP-DLV-pilot-debrief.md
  - file: docs/capabilities/delivery/CAP-DLV-project-policy.md
  - file: docs/capabilities/delivery/CAP-DLV-proposal-acceptance.md
  - file: docs/capabilities/delivery/CAP-DLV-proposal-authoring.md
  - file: docs/capabilities/delivery/CAP-DLV-proposal-handoff.md
  - file: docs/capabilities/delivery/CAP-DLV-proposal-planning.md
  - file: docs/capabilities/delivery/CAP-DLV-sdd-baseline-adoption.md
  - file: docs/capabilities/delivery/CAP-DLV-spec-bundles.md
  - file: docs/capabilities/delivery/CAP-DLV-workflow-envelopes.md
  - file: docs/capabilities/delivery/CAP-DLV-workflow-orchestration.md
  - file: docs/capabilities/distribution/CAP-DIST-agent-projections.md
  - file: docs/capabilities/distribution/CAP-DIST-content-packages.md
  - file: docs/capabilities/distribution/CAP-DIST-context-and-playbooks.md
  - file: docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md
  - file: docs/capabilities/documents/CAP-DOCS-docs-bundle.md
  - file: docs/capabilities/documents/CAP-DOCS-document-lookup.md
  - file: docs/capabilities/documents/CAP-DOCS-document-search.md
  - file: docs/capabilities/governance/CAP-GOV-spec-rules.md
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
  - file: docs/capabilities/harness/CAP-HARN-command-mount.md
  - file: docs/capabilities/integration/CAP-INT-mcp-services.md
  - file: docs/capabilities/traceability/CAP-TRACE-code-entrypoints.md
  - file: docs/capabilities/worktree/CAP-WT-task-worktrees.md
  - file: docs/designs/delivery/DESIGN-adaptive-extension-schema/design.md
  - file: docs/designs/delivery/DESIGN-proposal-handoff/design.md
  - file: docs/designs/delivery/DESIGN-spec-wave-execution/design.md
  - file: docs/designs/delivery/DESIGN-workflow-stage-evaluation/design.md
  - file: docs/development/ci-cd.md
  - file: docs/development/reference/README.md
  - file: docs/development/reference/adaptive.md
  - file: docs/development/reference/distribution.md
  - file: docs/development/reference/docs.md
  - file: docs/development/reference/spec.md
  - file: docs/domain/delivery/DOMAIN-feedback-lifecycle.md
  - file: docs/domain/distribution/DOMAIN-bundle-selection-and-installation.md
  - file: docs/operations/OPS-distribution-sync.md
  - file: docs/operations/OPS-spec-wave-recovery.md
  - file: docs/usecases/collaboration/UC-run-parallel-work-safely.md
  - file: docs/usecases/delivery/UC-adopt-sdd-from-adaptive-development.md
  - file: docs/usecases/delivery/UC-advance-an-idea.md
  - file: docs/usecases/delivery/UC-drive-development-to-integration.md
  - file: docs/usecases/delivery/UC-extend-adaptive-development.md
  - file: docs/usecases/delivery/UC-plan-and-hand-off-a-proposal.md
  - file: docs/usecases/delivery/UC-route-development-intent.md
  - file: docs/usecases/governance/UC-keep-the-living-spec-consistent.md
  - file: docs/usecases/harness/UC-adopt-in-an-existing-repository.md
---

# [Blueprint] PROP-unify-development-installation — Unified development installation

## 1. System Capabilities Plan

Keep current rule IDs on delivery, replacing draft titles with their original names except for
the obsolete distribution-specific overlay name. Check and repair its references then.
Retain existing evidence, role limits, refusal codes and unrelated clauses in each replacement.

### `CAP-DLV-adaptive-development`

1. **Paired installation**: Replaces **Independent installation**. WHEN a consumer installs
   `devkit-development`, the wheel MUST provide both command groups and the existing SDD
   extension registrations with exact document and harness dependencies.
2. **Shared bundle selection**: Replaces **Kernel selection**. WHEN a project selects
   `development`, sync MUST deploy both complete entry sets with the SDD assets, Adaptive
   references, five kernel roles, current-context template and one routing pointer.
3. **Development bundle name**: Replaces **One name**. The shared bundle MUST use
   `development`, retaining “adaptive development” in prose, `adaptive-dev` for the approach,
   entry skill and checkpoint basename, and `devkit adaptive` for commands.
4. **Legacy identity refusal**: The installation MUST reject `incubation` as a bundle
   (`SELECTION_INVALID`) or approach (`DEVELOPMENT_CONFIG_INVALID`) without falling back to
   `.devkit/incubation.md`.
5. **Asset-only selection**: Sync MUST leave approach, lifecycle authority, records,
   product documents and checkpoints unchanged without adding Adaptive subagents.
6. **Adaptive context**: WHEN starting Adaptive work, the Host and its roles MUST load
   the common context and the Adaptive guidance without implicit SDD execution.

Update kernel interfaces in `CAP-DLV-adaptive-kernel` for paired availability and
`adaptive/roles/<id>.md`. Keep the command group approach-independent and preserve
`[tool.devkit-adaptive]`, extension discovery and existing Git state paths.

### `CAP-DIST-agent-projections`

1. **Kernel overlay location**: Replaces **Bundle role files**. WHERE a bundle specializes
   a generic subagent, it MUST keep each managed role at `roles/<role>.md` relative to
   the bundle root except for the five Adaptive kernel overlays in
   `development`, which use `adaptive/roles/<role>.md`.

The exception isolates the Adaptive kernel from the workflow engine's role vocabulary.
Use `.devkit/managed/development/adaptive/roles/<role>.md` and the corresponding
`.devkit/overrides/development/adaptive/roles/<role>.md` override. Retain the document
kind, required role and generic subagent fields, optional skill, fixed generic limits,
skill-local placement and the ordinary workflow role lookup of `CAP-DLV-workflow-orchestration`.

### `CAP-DIST-sync-and-transactions`

1. **Development removal**: WHEN a project deselects development, sync MUST withdraw
   receipt ownership of both approaches together, removing only unchanged owned files
   and preserving user-owned work under `CAP-DIST-workspace-ownership`.
2. **Legacy selection conflicts**: IF adoption encounters an opt-out, ambiguous override,
   mixed release or conflicting path, THEN the upgrade procedure MUST show the conflict
   and recovery options before any live project write.
3. **Upgrade preview**: WHEN adopting the paired installation, the upgrade procedure MUST
   preview the dependency, preset, override and managed path changes against the current
   project, with a verified restoration path.
4. **Explicit pairing**: The `development` bundle MUST require explicit selection and expose
   no single-approach preset.
5. **Workflow binding preservation**: IF adoption changes or loses a project's effective
   stage contract, THEN the upgrade procedure MUST stop before live changes until a
   verified explicit mapping preserves its behavior.
6. **Edited projection recovery**: IF `ORPHAN_LEFT` identifies a surviving host entry,
   THEN the removal procedure MUST report its location and manual recovery before
   declaring the host clear.

Keep the task choice rules intact. Document the distinction between installed extensions
and selected assets in `CAP-DIST-content-packages`, `CAP-DIST-context-and-playbooks` and
`CAP-DOCS-docs-bundle`. Keep generic sync semantics and the ownership rules of
`CAP-DIST-workspace-ownership` unchanged.

### `CAP-HARN-agent-guidance`

1. **Selected context**: Replaces **Context first**. WHILE a task is SDD, each agent
   MUST load `devkit get-context development` and the SDD document once per context before
   lifecycle work, retaining separate docs loading and per-action instructions.
2. **Common routing pointer**: Replaces **One pointer in `AGENTS.md`**. WHEN guidance is
   enabled, the bundle MUST contribute one short line directing agents to resolve new
   requests, verify continuations and stop for missing prerequisites.
3. **Shared template paths**: Replaces **Templates by path**. Agents MUST use the shared
   docs templates and `.devkit/managed/development/templates/proposal.md` for proposals
   while retaining one-time, project-owned seeds.
4. **Approach skill names**: Replaces **Skill names**. Development MUST preserve the SDD
   `spec` and `spec-<procedure>` names and the Adaptive `adaptive-dev` and `steer` names.

Update the manifest table, path examples, constitution split, readiness checks and
playbook names. Preserve intake discovery, task attribution, intended-direction and
runtime evidence rules in both documents.

### `CAP-DLV-delivery-roles`

1. **Paired SDD roles**: Replaces **Spec role files**. The development bundle MUST ship
   challenger, code-reviewer, scout, implementer, reconcile-reviewer and ux-reviewer
   under `roles/` with common then SDD context and unchanged returns and probe limits.
2. **Paired challenger**: Replaces **Bidirectional challenger**. The development bundle's
   challenger MUST apply the same direction axes, evidence rule, two-sided complexity
   test and simplest compliant design criterion at every effort.

### `CAP-DLV-sdd-baseline-adoption`

1. **Baseline during paired setup**: Replaces **Preparation state**. WHILE preparing
   the baseline, the agent MUST keep the Adaptive approach even when installing or
   selecting development, until explicit activation.

Use `development/sdd-baseline` for retrieval. Update all other bundle-qualified playbook
examples and consumers. Preserve aliases that the exact lookup contract supports.

### `CAP-DOCS-document-lookup`

1. **Planning status overlay**: Replaces **devkit-spec's overlay**. WHEN the paired wheel
   is installed, its `spec` overlay MUST keep displaying draft proposals as reviewing
   with the planning branch when that branch exists locally or fetched.

### `CAP-DLV-deep-research`

1. **Independent research**: Replaces **Independent installation**. The research bundle
   MUST remain usable with docs and catalog alone under the default SDD approach.

### `CAP-DLV-maintenance-sweep`

1. **Independent drift check**: Replaces **Docs drift without spec**. The checklist MUST
   remain usable without docs or development, retaining intended-direction, stale-marker
   and missing-test handling where they are installed.

### Unchanged behavior with new provider attribution

In the following rules replace the wheel credit with `devkit-development` and retain
the original module, predicates, bounds, payload and errors. Keep the current rule IDs.

### `CAP-DLV-proposal-planning`

1. **Paired active work**: Replaces **Active-work sources**. The paired wheel's SDD
   provider MUST use the same checkout and committed activity-branch sources and bounds.
2. **Paired blockers**: Replaces **Blocker sources**. The paired wheel's SDD provider
   MUST report the same blockers on the active-work pass.

### `CAP-DLV-spec-bundles`

1. **Paired spec overlay**: Replaces **Active spec units**. The paired wheel's active-work
   provider MUST retain the existing open-unit status and declared target filters.

### `CAP-COLL-work-scope-registry`

1. **Paired cleanup**: Replaces **Cleanup after finish**. The paired wheel's SDD cleanup
   MUST retain both the classic post-finish and local scoped integration contracts.

### `CAP-GOV-spec-rules`

1. **Paired hygiene**: Replaces **Planned rule notices**. The paired wheel MUST register
   `spec-planned-rules` with unchanged notice criteria and non-blocking behavior.

Update the remaining listed capability owners' package references, entrypoints and tests.
Preserve version output in `CAP-HARN-command-mount`, project policy and SDD checks for
bound artifacts. Replace standalone setup and prerequisite prose in
`CAP-DLV-delivery-workflows`, including explicit development selection alongside docs.
Retain document-only search and the new wheel's search extra.

## 2. Use Cases Plan

In `UC-extend-adaptive-development`, `UC-route-development-intent` and `UC-advance-an-idea`,
show both explicit entries against the opposite default and the next ordinary request.
Update prerequisites, paths and recovery for adoption, planning, delegation and integration
in the other listed use cases. Keep explicit baseline adoption distinct from a single task.

## 3. Architecture & Decision Impact

Reflect one optional layer in `ARCH-01-introduction-and-goals`, `ARCH-04-1-ecosystem-boundaries`,
`ARCH-04-2-delivery-policy`, `ARCH-05-1-containers`, `ARCH-05-2-components` and
`ARCH-05-3-command-plugins`. Adjust the component diagram, test evidence in
`ARCH-04-delivery-strategy` and the release and consumer examples in `ARCH-07-deployment`.
Record the two-module exception in the repository guide. Keep generic-first placement,
exact pins, release history and module-level import and test selection boundaries.
Handoff promotes the paired installation decision and adds the partial supersession
pointers. Retain prior rationale. Repair promoted draft traces with delivered rule IDs.

## 4. Development Conventions & Governance

- **Design**. Update the role lookup and source links in `DESIGN-adaptive-extension-schema`
  against the kernel role mapping. Repair moved source and test links in the other listed
  designs against the new wheel. Check role and workflow resolution. Existing transaction
  and receipt formats stay intact.
- **Domain**. Show paired availability, explicit selection and deployed entries in
  `DOMAIN-bundle-selection-and-installation` against config and receipt examples. Fix the
  source link in `DOMAIN-feedback-lifecycle`. Verify the no-selection and deselection cases.
- **Operations**. Map preflight conflicts, interrupted sync and failed post-upgrade checks
  in `OPS-distribution-sync` to the installation guide and existing journal advisories.
  Verify with failure injection and a clean second sync. Repair the moved recovery links
  in `OPS-spec-wave-recovery`. No change to wave adjudication.
- **Release and references**. Update repository configuration, reference pages, CI,
  package documentation and installation guide in the same delivery. Keep historical
  inventories and completed work immutable. Revalidate active links and evidence paths
  after the move, including contracts added on the delivery base.

## 5. System Before & After Comparison

Teams make one installation and selection decision. Individual tasks retain their own
approach. Removing the pair leaves project work and unrelated capabilities available.
