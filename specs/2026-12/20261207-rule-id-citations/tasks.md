---
id: TASKS-rule-id-citations
spec: SPEC-rule-id-citations
plan: PLAN-rule-id-citations
---

# Task Breakdown: `SPEC-rule-id-citations` Cite capability rules by rule ID across the Living Spec

Wave 1 leaves receive only their listed documents and write their report to the ignored `scratch/inventory-T-NN.md`.
The orchestrator merges the reports into `inventory.md`, keeps every Unit record and verifies the combined tree
against every acceptance criterion, repairing a leaf finding inside the Wave 1 boundaries.

## Wave 1

- [ ] [T-01] Convert the rule-number citations of the contract-evidence, document-search, documentation-ownership and
  document-lookup capabilities by the mapping procedure of `PLAN-rule-id-citations`.
  - **_Boundary**: `docs/capabilities/documents/CAP-DOCS-contract-evidence.md`,
    `docs/capabilities/documents/CAP-DOCS-document-search.md`,
    `docs/capabilities/documents/CAP-DOCS-documentation-ownership.md`,
    `docs/capabilities/documents/CAP-DOCS-document-lookup.md`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06_
  - _Depends-On: none_
  - _Exit-Check: uv run devkit rules check docs/capabilities/documents_

- [ ] [T-02] Convert the rule-number citations of the document-model, namespaces, code-entrypoints, spec-rules,
  repository-viewer, agent-cli-toolkit, work-scope-registry and isolated-execution capabilities.
  - **_Boundary**: `docs/capabilities/documents/CAP-DOCS-document-model.md`,
    `docs/capabilities/documents/CAP-DOCS-namespaces.md`,
    `docs/capabilities/traceability/CAP-TRACE-code-entrypoints.md`,
    `docs/capabilities/governance/CAP-GOV-spec-rules.md`,
    `docs/capabilities/viewer/CAP-VIEW-repository-viewer.md`,
    `docs/capabilities/cli/CAP-CLI-agent-cli-toolkit.md`,
    `docs/capabilities/collaboration/CAP-COLL-work-scope-registry.md`,
    `docs/capabilities/harness/CAP-HARN-isolated-execution.md`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06_
  - _Depends-On: none_
  - _Exit-Check: uv run devkit rules check docs/capabilities_

- [ ] [T-03] Convert the rule-number citations of the delivery capabilities.
  - **_Boundary**: `docs/capabilities/delivery/`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06_
  - _Depends-On: none_
  - _Exit-Check: uv run devkit rules check docs/capabilities/delivery_

- [ ] [T-04] Convert the rule-number citations of the ADRs of 2026-10 and of 2026-11-02 to 2026-11-06.
  - **_Boundary**: `docs/decisions/2026-10/`,
    `docs/decisions/2026-11/20261102-adaptive-development-and-research.md`,
    `docs/decisions/2026-11/20261102-delivery-approval-and-lifecycle-authority.md`,
    `docs/decisions/2026-11/20261102-release-handbook.md`,
    `docs/decisions/2026-11/20261104-consolidation-terminology.md`,
    `docs/decisions/2026-11/20261104-history-branch-publication.md`,
    `docs/decisions/2026-11/20261104-inspected-state-identity.md`,
    `docs/decisions/2026-11/20261104-namespace-milestone-roots.md`,
    `docs/decisions/2026-11/20261104-namespace-steering-directories.md`,
    `docs/decisions/2026-11/20261104-namespace-steering-registers.md`,
    `docs/decisions/2026-11/20261104-opt-in-maintenance-history.md`,
    `docs/decisions/2026-11/20261104-skill-local-research-roles.md`,
    `docs/decisions/2026-11/20261105-deliverable-driven-research.md`,
    `docs/decisions/2026-11/20261105-explicit-solution-exploration.md`,
    `docs/decisions/2026-11/20261105-uiux-improvement-workflow-boundary.md`,
    `docs/decisions/2026-11/20261106-skill-local-swarm-roles.md`,
    `docs/decisions/2026-11/20261106-worktree-isolated-parallel-workers.md`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06_
  - _Depends-On: none_
  - _Exit-Check: uv run devkit rules check docs/decisions/2026-10 docs/decisions/2026-11_

- [ ] [T-05] Convert the rule-number citations of the ADRs of 2026-11-10 to 2026-11-17.
  - **_Boundary**: `docs/decisions/2026-11/20261110-adaptive-assignment-commands.md`,
    `docs/decisions/2026-11/20261110-adaptive-dev-distribution.md`,
    `docs/decisions/2026-11/20261110-adaptive-requires-document-system.md`,
    `docs/decisions/2026-11/20261110-impeccable-session-authority.md`,
    `docs/decisions/2026-11/20261110-remove-plan-intent-gate.md`,
    `docs/decisions/2026-11/20261110-role-worker-subagent.md`,
    `docs/decisions/2026-11/20261110-verification-execution-ownership.md`,
    `docs/decisions/2026-11/20261113-coordinator-led-adaptive-delegation.md`,
    `docs/decisions/2026-11/20261113-impeccable-context-links.md`,
    `docs/decisions/2026-11/20261113-impeccable-question-relay.md`,
    `docs/decisions/2026-11/20261113-uiux-task-approved-run.md`,
    `docs/decisions/2026-11/20261116-formal-document-delivery-integration.md`,
    `docs/decisions/2026-11/20261116-problem-first-formal-document-openings.md`,
    `docs/decisions/2026-11/20261116-recorded-formal-docs-assessment.md`,
    `docs/decisions/2026-11/20261117-formal-document-closings.md`,
    `docs/decisions/2026-11/20261117-impeccable-upfront-ask.md`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06_
  - _Depends-On: none_
  - _Exit-Check: uv run devkit rules check docs/decisions/2026-11_

- [ ] [T-06] Convert the rule-number citations of the ADRs of 2026-12 and of the use case, domain, operations and
  design documents.
  - **_Boundary**: `docs/decisions/2026-12/`,
    `docs/usecases/delivery/UC-adopt-sdd-from-adaptive-development.md`,
    `docs/domain/delivery/DOMAIN-delivery-relationships.md`,
    `docs/domain/distribution/DOMAIN-override-lifecycle.md`,
    `docs/operations/OPS-assignment-attention-routing.md`,
    `docs/operations/OPS-search-mode-and-model-routing.md`,
    `docs/designs/delivery/DESIGN-workflow-stage-evaluation/design.md`,
    `docs/designs/delivery/DESIGN-spec-wave-execution/design.md`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06_
  - _Depends-On: none_
  - _Exit-Check: uv run devkit rules check docs/decisions/2026-12 docs/usecases docs/domain docs/operations docs/designs_
