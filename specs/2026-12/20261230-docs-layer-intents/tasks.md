---
id: TASKS-docs-layer-intents
spec: SPEC-docs-layer-intents
plan: PLAN-docs-layer-intents
---

# Task Breakdown for `SPEC-docs-layer-intents`

## Phase 1: Document purposes and Knowledge guidance

- [ ] **Task 1.1** Record the approved purposes and ownership links.
  - _Boundary:_ `docs/direction/intents/documents/`, `docs/behavior/capabilities/documents/`, `docs/README.md`
  - _Requirements: AC-01_
  - **Verification** Check all 22 records and purpose links with docs choices.
- [ ] **Task 1.2** Align installed instructions, contracts and tests for verified findings.
  - _Boundary:_ `packages/devkit-docs/`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/`, `packages/devkit-development/tests/`, `docs/direction/decisions/2026-12/`, `docs/behavior/capabilities/documents/`, `docs/behavior/capabilities/harness/`, `docs/behavior/usecases/documents/`, `docs/reference/development/reference/docs.md`, `.devkit/installation.json` (sync output)
  - _Requirements: AC-02_
  - **Verification** Run installed bundle tests, rules, lint, types and affected tests.
