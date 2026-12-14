---
id: TASKS-diagram-examples
spec: SPEC-diagram-examples
plan: PLAN-diagram-examples
---

# Task Breakdown for `SPEC-diagram-examples`

- [x] **Task 1** Share a system overview between the project and architecture indexes.
  - **_Boundary**: `README.md`, `docs/architecture/README.md`, `docs/architecture/assets/`
  - _Requirements: AC-01_
  - **Verification** Check both relative links resolve to one SVG and inspect its labels.
- [x] **Task 2** Illustrate subsystem dependencies and the worktree lifecycle.
  - **_Boundary**: `docs/architecture/ARCH-05-2-components.md`, `docs/architecture/ARCH-06-runtime-view.md`, `docs/architecture/assets/`
  - _Requirements: AC-01, AC-02_
  - **Verification** Compare the SVG edges and Mermaid messages with the chapter text.
- [x] **Task 3** Show and index the two delivery sequences.
  - **_Boundary**: `docs/usecases/README.md`, `docs/usecases/delivery/UC-plan-and-hand-off-a-proposal.md`, `docs/usecases/delivery/UC-drive-development-to-integration.md`
  - _Requirements: AC-02_
  - **Verification** Check the sequences against the numbered scenarios and inspect both index entries.
- [x] **Task 4** Guide authors to the examples from the docs bundle.
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/templates/usecase.md`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/seed/docs/`, `.devkit/installation.json` (sync output)
  - _Requirements: AC-03_
  - **Verification** Confirm links resolve to the two indexes and no samples ship. Run `uv run devkit sync --check` and `uv run devkit rules check`.
