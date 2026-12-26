---
id: TASKS-verification-environment
spec: SPEC-verification-environment
plan: PLAN-verification-environment
---

# Task Breakdown for `SPEC-verification-environment`

## Phase 1. Verification guidance

- [x] **Task 1**: Document and exercise the Git probe and conditional release tool comparison.
  - **_Boundary**: `docs/reference/development/setup.md`, `docs/reference/development/ci-cd.md`
  - _Requirements: AC-01_
  - **Verification**: `git --no-lazy-fetch rev-parse HEAD` and the release version commands in CI/CD.
- [x] **Task 2**: Document and exercise an isolated run with external fixture paths.
  - **_Boundary**: `docs/reference/development/ci-cd.md`
  - _Requirements: AC-02_
  - **Verification**: Run the CI/CD `devkit exec start` example and inspect its result and plain fixture path.
