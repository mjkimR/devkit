---
id: TASKS-retro
spec: SPEC-retro
plan: PLAN-retro
---

# Task Breakdown: `SPEC-retro` Review tool and skill use with a global retro

## Phase 1: Implementation

- [x] **Task 1.1**: Ship the global retrospective with its contract, projection checks and usage guidance.
  - **_Boundary**: `bundles/devkit-essential/`, `docs/capabilities/distribution/CAP-DIST-essential-bundle.md`, `docs/architecture/ARCH-05-1-containers.md`, `docs/architecture/ARCH-05-2-components.md`, `guides/install/bundle-recommendations.md`, `.devkit/installation.json` (sync output)
  - _Requirements: AC-01, AC-02, AC-03, AC-04_
  - **Verification**: `just test essential`, `just lint-check`, `just check`, `just test-affected` and scenario walkthrough.
