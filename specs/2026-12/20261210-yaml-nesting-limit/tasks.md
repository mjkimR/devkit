---
id: TASKS-yaml-nesting-limit
spec: SPEC-yaml-nesting-limit
plan: PLAN-yaml-nesting-limit
---

# Task Breakdown: `SPEC-yaml-nesting-limit` Frontmatter nesting past the YAML parser limit is invalid YAML

- [ ] **Task 1**: Replace the release-bound deep-nesting test with forced-limit, any-release and within-limit tests
  - **_Boundary**: `packages/devkit-core/tests/unit/core/test_frontmatter.py`
  - _Requirements: AC-01, AC-02, AC-03_
  - **Verification**: `just test core packages/devkit-core/tests/unit/core/test_frontmatter.py`, and the same file under `uv run --with pyyaml==6.0.4 pytest`
- [ ] **Task 2**: State the nesting-limit behavior in the frontmatter grammar rule and the core reference
  - **_Boundary**: `docs/capabilities/documents/CAP-DOCS-document-model.md`, `docs/development/reference/core.md`
  - _Requirements: AC-04_
  - **Verification**: `uv run devkit rules check`
- [ ] **Task 3**: Name devkit-core beside devkit-dist as a `contract` marker declarer in the two ADRs
  - **_Boundary**: `docs/decisions/2026-12/20261203-contract-marker-plugin.md`, `docs/decisions/2026-12/20261207-warning-contract-validation.md`
  - _Requirements: AC-05_
  - **Verification**: `uv run devkit rules check`
- [ ] **Task 4**: Resolve the source feedback with a link to this unit
  - **_Boundary**: `specs/2026-12/20261210-adaptive-kernel-followups/feedback/pyyaml-604-nesting-depth-smoke.md`
  - _Requirements: AC-01_
  - **Verification**: `uv run devkit rules check`
