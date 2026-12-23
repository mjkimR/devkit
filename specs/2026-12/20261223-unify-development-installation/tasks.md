---
id: TASKS-unify-development-installation
spec: SPEC-unify-development-installation
plan: PLAN-unify-development-installation
---

# Task breakdown for `SPEC-unify-development-installation`

## Phase 1. Coordinated cutover

- [x] **Task 1**: Combine Python owners and asset trees, migrate registrations, commands, consumers and tests.
  - **_Boundary**: packages/devkit-development/, packages/devkit-spec/, packages/devkit-adaptive/, packages/devkit-dist/, packages/devkit-agt/, packages/devkit-docs/, libs/, tools/devkit-dev/, extensions/, bundles/, pyproject.toml, uv.lock, .devkit/architecture.toml, .devkit/config.toml, AGENTS.md, .github/workflows/, scripts/, tests/, justfile, .devkit/installation.json (sync output), AGENTS.md (sync output), .devkit/config.toml (sync output), docs/_archive/operations/OPS-assignment-attention-routing.md, docs/capabilities/collaboration/CAP-COLL-work-scope-registry.md, docs/capabilities/delivery/CAP-DLV-adaptive-development.md, docs/capabilities/delivery/CAP-DLV-adaptive-kernel.md, docs/capabilities/delivery/CAP-DLV-backlog-and-milestones.md, docs/capabilities/delivery/CAP-DLV-delivery-roles.md, docs/capabilities/delivery/CAP-DLV-delivery-workflows.md, docs/capabilities/delivery/CAP-DLV-project-policy.md, docs/capabilities/delivery/CAP-DLV-proposal-acceptance.md, docs/capabilities/delivery/CAP-DLV-proposal-authoring.md, docs/capabilities/delivery/CAP-DLV-proposal-handoff.md, docs/capabilities/delivery/CAP-DLV-proposal-planning.md, docs/capabilities/delivery/CAP-DLV-sdd-baseline-adoption.md, docs/capabilities/delivery/CAP-DLV-spec-bundles.md, docs/capabilities/governance/CAP-GOV-spec-rules.md, docs/capabilities/harness/CAP-HARN-agent-guidance.md, docs/capabilities/harness/CAP-HARN-command-mount.md, docs/capabilities/integration/CAP-INT-mcp-services.md, docs/capabilities/traceability/CAP-TRACE-code-entrypoints.md, docs/designs/delivery/DESIGN-adaptive-extension-schema/design.md, docs/designs/delivery/DESIGN-proposal-handoff/design.md, docs/designs/delivery/DESIGN-spec-wave-execution/design.md, docs/designs/delivery/DESIGN-workflow-stage-evaluation/design.md, docs/domain/delivery/DOMAIN-feedback-lifecycle.md, docs/operations/OPS-spec-wave-recovery.md, docs/usecases/collaboration/UC-run-parallel-work-safely.md, docs/usecases/delivery/UC-adopt-sdd-from-adaptive-development.md, docs/usecases/delivery/UC-advance-an-idea.md, docs/usecases/delivery/UC-drive-development-to-integration.md, docs/usecases/delivery/UC-extend-adaptive-development.md, docs/usecases/delivery/UC-plan-and-hand-off-a-proposal.md, docs/usecases/delivery/UC-route-development-intent.md
  - _Requirements: AC-01, AC-02, AC-03_
  - **Verification**: just test-affected and isolated wheel checks
- [x] **Task 2**: Rehearse migration, failed verification, removal and reinstall. Update consumer recipes.
  - **_Boundary**: packages/devkit-development/tests/, tests/e2e/, guides/, README.md, packages/devkit-development/README.md
  - _Requirements: AC-04, AC-05_
  - **Verification**: isolated adoption and withdrawal tests
