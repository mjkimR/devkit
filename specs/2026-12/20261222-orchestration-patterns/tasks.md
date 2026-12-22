---
id: TASKS-orchestration-patterns
spec: SPEC-orchestration-patterns
plan: PLAN-orchestration-patterns
---

# Task Breakdown: `SPEC-orchestration-patterns`

## Phase 1: Implementation

- [x] **Task 1.1**: Ship five independently usable patterns and route both installation forms.
  - **_Boundary**: bundles/devkit-essential/, .devkit/installation.json (sync output), docs/capabilities/distribution/CAP-DIST-essential-bundle.md, docs/development/reference/docs.md (scope extension: keep the essential:subagents reference current)
  - _Requirements: AC-01_
  - **Verification**: Run essential bundle integration tests.
- [x] **Task 1.2**: Select patterns in domain coordinators and retain local rules.
  - **_Boundary**: bundles/devkit-catalog/, packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/lens-fan-out.md, packages/devkit-spec/tests/, docs/capabilities/delivery/, docs/capabilities/harness/
  - _Requirements: AC-02_
  - **Verification**: Run catalog and spec tests and inspect direct paths.
