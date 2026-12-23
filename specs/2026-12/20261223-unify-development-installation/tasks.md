---
id: TASKS-unify-development-installation
spec: SPEC-unify-development-installation
plan: PLAN-unify-development-installation
---

# Task breakdown for `SPEC-unify-development-installation`

## Phase 1. Coordinated cutover

- [ ] **Task 1**: Combine Python owners and asset trees, migrate registrations, commands, consumers and tests.
  - **_Boundary**: packages/devkit-development/, packages/devkit-spec/, packages/devkit-adaptive/, packages/devkit-dist/, packages/devkit-agt/, packages/devkit-docs/, libs/, tools/devkit-dev/, extensions/, bundles/, pyproject.toml, uv.lock, .devkit/architecture.toml, .devkit/config.toml, AGENTS.md, .github/workflows/, scripts/, tests/, justfile
  - _Requirements: AC-01, AC-02, AC-03_
  - **Verification**: just test-affected and isolated wheel checks
- [ ] **Task 2**: Rehearse migration, failed verification, removal and reinstall. Update consumer recipes.
  - **_Boundary**: packages/devkit-development/tests/, tests/e2e/, guides/, README.md, packages/devkit-development/README.md
  - _Requirements: AC-04, AC-05_
  - **Verification**: isolated adoption and withdrawal tests
