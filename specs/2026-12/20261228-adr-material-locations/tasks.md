---
id: TASKS-adr-material-locations
spec: SPEC-adr-material-locations
plan: PLAN-adr-material-locations
---

# Task breakdown for `SPEC-adr-material-locations`

## Phase 1

- [x] **Task 1.1** Update shared paths, seeds, live docs, guides and governance fixtures.
  - _Boundary: packages/devkit-dist/, packages/devkit-docs/, packages/devkit-agt/, tools/devkit-dev/, docs/, guides/, .devkit/config.toml, .devkit/installation.json (sync output)_
  - _Requirements: AC-01_
  - **Verification** Check ID resolution and compare moved files.
- [x] **Task 1.2** Align writers, research workflows, viewer and their tests.
  - _Boundary: packages/devkit-development/, bundles/, extensions/devkit-viewer/_
  - _Requirements: AC-01, AC-02_
  - **Verification** Run affected tests and frontend checks.
