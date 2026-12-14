---
id: TASKS-lean-doc-guidance
spec: SPEC-lean-doc-guidance
plan: PLAN-lean-doc-guidance
---

# Task Breakdown for `SPEC-lean-doc-guidance`

- [ ] **Task 1** Clarify goal selection, contract ownership and outcome coverage in the writing instructions.
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/`
  - _Requirements: AC-01, AC-02, AC-03_
  - **Verification**: Apply the instructions to the shared goal, cache order and refusal examples in the spec.

- [ ] **Task 2** Align supporting prompts where needed and refresh the installation receipt.
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/templates/capability.md`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/templates/usecase.md`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/seed/docs/capabilities/README.md`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/seed/docs/usecases/README.md`, `.devkit/installation.json` (sync output)
  - _Requirements: AC-01, AC-02, AC-03, AC-04_
  - **Verification**: Compare templates and seed guidance with the instructions. Run `uv run pytest packages/devkit-docs/tests/integration/bundles/docs/` and `uv run devkit sync --check`.
