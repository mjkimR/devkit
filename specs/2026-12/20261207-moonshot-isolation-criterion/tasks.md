---
id: TASKS-moonshot-isolation-criterion
spec: SPEC-moonshot-isolation-criterion
plan: PLAN-moonshot-isolation-criterion
---

# Task Breakdown: `SPEC-moonshot-isolation-criterion` Moonshot native isolation criterion and follow-ups

## Phase 1: Implementation

- [x] **Task 1.1**: Record the live probe as a material and state the native criterion in the capability
  - **_Boundary**: docs/materials/2026-12/20261207-moonshot-designer/20261207-moonshot-live-isolation-probe.md, docs/capabilities/distribution/CAP-DIST-agent-projections.md
  - _Requirements: AC-01, AC-02_
  - **Verification**: `uv run devkit rules check docs/capabilities/distribution/CAP-DIST-agent-projections.md docs/materials/2026-12/20261207-moonshot-designer`
- [x] **Task 1.2**: Resolve the live-check feedback and note the manual ADR repair on the citation feedback
  - **_Boundary**: specs/2026-12/20261207-moonshot-designer/feedback/moonshot-live-isolation-check-not-run.md, specs/2026-12/20261207-moonshot-designer/feedback/promoted-adr-keeps-draft-citations-after-landing.md
  - _Requirements: AC-03, AC-04_
  - **Verification**: `uv run devkit rules check specs/2026-12/20261207-moonshot-designer/feedback`
- [x] **Task 1.3**: Repair the ADR's draft citations to landed rule IDs
  - **_Boundary**: docs/decisions/2026-12/20261207-brief-only-moonshot-subagent.md
  - _Requirements: AC-04_
  - **Verification**: `uv run devkit rules check docs/decisions/2026-12/20261207-brief-only-moonshot-subagent.md`
- [x] **Task 1.4**: List `moonshot` with the docs-bundle subagents in the README and install guide
  - **_Boundary**: packages/devkit-docs/README.md, guides/install/bundle-recommendations.md
  - _Requirements: AC-05_
  - **Verification**: `rg -n moonshot packages/devkit-docs/README.md guides/install/bundle-recommendations.md`
- [x] **Task 1.5**: Run the repository checks on the final tree
  - **_Boundary**: specs/2026-12/20261207-moonshot-isolation-criterion/
  - _Requirements: AC-06_
  - **Verification**: `uv run devkit rules check --ci --base 940b182d5 && uv run devkit sync --check`
