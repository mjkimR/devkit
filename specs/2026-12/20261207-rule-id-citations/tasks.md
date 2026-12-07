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

- [x] [T-01] Convert the rule-number citations of the contract-evidence, document-search, documentation-ownership and
  document-lookup capabilities by the mapping procedure of `PLAN-rule-id-citations`.
  - **_Boundary**: `docs/capabilities/documents/CAP-DOCS-contract-evidence.md`,
    `docs/capabilities/documents/CAP-DOCS-document-search.md`,
    `docs/capabilities/documents/CAP-DOCS-documentation-ownership.md`,
    `docs/capabilities/documents/CAP-DOCS-document-lookup.md`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06_
  - _Depends-On: none_
  - _Exit-Check: uv run devkit rules check docs/capabilities/documents_

- [x] [T-02] Convert the rule-number citations of the document-model, namespaces, code-entrypoints, spec-rules,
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

- [x] [T-03] Convert the rule-number citations of the delivery capabilities.
  - **_Boundary**: `docs/capabilities/delivery/`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06_
  - _Depends-On: none_
  - _Exit-Check: uv run devkit rules check docs/capabilities/delivery_

- [x] [T-04] Convert the rule-number citations of the ADRs of 2026-10 and of 2026-11-02 to 2026-11-06.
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

- [x] [T-05] Convert the rule-number citations of the ADRs of 2026-11-10 to 2026-11-17.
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

- [x] [T-06] Convert the rule-number citations of the ADRs of 2026-12 and of the use case, domain, operations and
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

## Wave 2

- [x] [T-07] Convert the capability rules cited as "step N" that review-01 found outside the AC-01 search, by the mapping
  procedure of `PLAN-rule-id-citations`, and record them in `inventory.md`.
  - **_Boundary**: `docs/capabilities/delivery/CAP-DLV-proposal-handoff.md`,
    `docs/capabilities/delivery/CAP-DLV-proposal-planning.md`,
    `docs/capabilities/worktree/CAP-WT-task-worktrees.md`,
    `docs/capabilities/generated/CAP-GEN-tracked-artifacts.md`,
    `docs/decisions/2026-11/20261102-proposal-handoff.md`,
    `docs/decisions/2026-11/20261110-partial-supersession-statements.md`,
    `docs/decisions/2026-11/20261117-frontmatter-only-decision-status.md`,
    `docs/designs/delivery/DESIGN-proposal-handoff/design.md`
  - _Requirements: AC-02, AC-04, AC-05, AC-06_
  - _Depends-On: T-03_
  - _Exit-Check: uv run devkit rules check docs_

## Wave handoffs

### Wave 1 / attempt 1 — green

Starting HEAD `005890f0b`, observed base `a825e6b28`, tasks T-01 to T-06 dispatched concurrently as `implementer`
leaves in this checkout.

1. Changes by file and task: T-01 edited the four document capabilities it lists (66 citations); T-02 the eight
   capabilities it lists (38 citations); T-03 13 files under `docs/capabilities/delivery/`; T-04 16 ADRs of
   2026-11-02 to 2026-11-06 (none of 2026-10 needed an edit); T-05 its 16 ADRs; T-06 12 ADRs of 2026-12,
   `UC-adopt-sdd-from-adaptive-development`, `DOMAIN-delivery-relationships`, `DOMAIN-override-lifecycle`,
   `OPS-assignment-attention-routing`, `OPS-search-mode-and-model-routing` and `DESIGN-workflow-stage-evaluation`.
   75 tracked files changed, all inside the union of the Wave 1 boundaries; no untracked path outside the ignored
   `scratch/`. The orchestrator wrote `inventory.md` from the six leaf reports. No `(sync output)`: no bundle source
   changed.
2. Plan deviations and reasons: leaves dropped bold-name echoes beside a converted number ("rule 25, Deliverable
   framing") because the slug carries the name; `CAP-HARN-isolated-execution` "Rules 1–9" cites its section 3,
   whose items have no bold names (spec assumption 3). Leaves shared the session scratchpad for helper scripts and
   two overwrote each other's helpers; union inspection cannot attribute a sibling edit, so the orchestrator
   compared the combined diff word by word against the base instead.
3. Checks on the combined tree: `uv run devkit rules check docs` (errors=0 warnings=0); `scratch/compare_rules.py
   a825e6b28` (rule IDs and order unchanged in all 25 changed capabilities, frontmatter unchanged in all 75 files,
   every word-level change a citation replacement); the AC-01 search and its wrapped form leave only excluded
   matches; `git diff --check` clean; `just test-affected --base a825e6b28` (33 passed).
4. Remaining issues: 9 unresolved citations (7 point at unnamed numbered items of `CAP-DOCS-namespaces`, 2 at the
   replaced rejection rule of `CAP-DLV-proposal-planning`), listed in `inventory.md`.
5. Next-wave inputs, disposition and any user question: none; no later wave.

### Wave 2 / attempt 1 — green

Starting HEAD `80c84aa26` plus the review-01 envelope, observed base `a825e6b28`, task T-07 run by the orchestrator in
this checkout (no leaf).

1. Changes by file and task: T-07 converted 29 "step N" citations of named rules in the eight files of its boundary;
   the orchestrator added the review-01 section to `inventory.md`, reclassified the `CAP-HARN-isolated-execution`
   row as unresolved and removed the trailing blank line of this file.
2. Plan deviations and reasons: the AC-01 search does not cover "step N"; the review-01 section records the extra
   search and its exclusions instead of widening the AC, because `docs/usecases/` cites its own steps throughout.
3. Checks on the combined tree: `uv run devkit rules check docs` (errors=0); `scratch/compare_rules.py a825e6b28`
   (structural problems 0; every flagged hunk a citation replacement); `git diff --check a825e6b28` clean.
4. Remaining issues: the 10 unresolved citations listed in `inventory.md`.
5. Next-wave inputs, disposition and any user question: none.
