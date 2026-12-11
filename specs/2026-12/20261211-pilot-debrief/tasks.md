---
id: TASKS-pilot-debrief
spec: SPEC-pilot-debrief
plan: PLAN-pilot-debrief
---

# Task Breakdown: `SPEC-pilot-debrief` Pilot Debrief Catalog Skill

## Phase 1: Implementation

- [x] **Task 1.1**: Bundle, skill, registration and integration tests
  - **_Boundary**: packages/devkit-catalog/src/devkit_catalog/pilot_debrief/, packages/devkit-catalog/pyproject.toml, .devkit/architecture.toml, packages/devkit-catalog/tests/integration/bundles/test_pilot_debrief.py
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-07, AC-08, AC-09_
  - **Verification**: `uv run pytest packages/devkit-catalog/tests/integration/bundles`
- [x] **Task 1.2**: Installed-consumer e2e test and smoke inventory
  - **_Boundary**: packages/devkit-catalog/tests/e2e/bundles/pilot_debrief/, tests/e2e/smoke.sh
  - _Requirements: AC-02, AC-10_
  - **Verification**: `uv run pytest packages/devkit-catalog/tests/e2e/bundles/pilot_debrief`
- [x] **Task 1.3**: Living Spec, architecture, decision traces and guides
  - **_Boundary**: docs/capabilities/delivery/CAP-DLV-pilot-debrief.md, docs/usecases/delivery/UC-debrief-an-agent-session.md, docs/architecture/ARCH-05-2-components.md, docs/decisions/2026-12/20261211-pilot-debrief-conversation-first.md, packages/devkit-catalog/README.md, guides/install/bundle-recommendations.md
  - _Requirements: AC-11_
  - **Verification**: `uv run devkit rules check`
