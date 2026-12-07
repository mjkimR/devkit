---
id: TASKS-moonshot-designer
spec: SPEC-moonshot-designer
plan: PLAN-moonshot-designer
---

# Task Breakdown: `SPEC-moonshot-designer` Moonshot designer subagent for unanchored alternatives

## Phase 1: Implementation

- [x] **Task 1.1**: The `moonshot` subagent contract in the `docs` bundle's `core` preset, with its projection and contract tests and sync outputs
  - **_Boundary**: packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/subagents/moonshot.md, packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/bundle.toml, packages/devkit-docs/tests/integration/bundles/docs/test_moonshot_subagent.py, packages/devkit-docs/tests/integration/bundles/docs/test_generic_subagents.py, .devkit/installation.json (sync output)
  - _Requirements: AC-01, AC-02, AC-05_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/integration/bundles/docs/test_moonshot_subagent.py packages/devkit-docs/tests/integration/bundles/docs/test_generic_subagents.py && uv run devkit sync --check`
- [x] **Task 1.2**: Spec Planning guidance that runs, briefs, routes and records the moonshot, with sync outputs
  - **_Boundary**: packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/planning.md, packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/planning-worker.md.jinja, packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-delegate/SKILL.md, .devkit/installation.json (sync output)
  - _Requirements: AC-04, AC-05_
  - **Verification**: `uv run pytest packages/devkit-spec/tests/integration/bundles/spec && uv run devkit sync --check`
- [x] **Task 1.3**: Land the blueprint's drafts in the three Living Spec targets and record the live isolation check
  - **_Boundary**: docs/capabilities/distribution/CAP-DIST-agent-projections.md, docs/capabilities/documents/CAP-DOCS-document-model.md, docs/capabilities/delivery/CAP-DLV-proposal-planning.md, specs/2026-12/20261207-moonshot-designer/
  - _Requirements: AC-03, AC-06_
  - **Verification**: `uv run devkit rules check docs/capabilities/distribution/CAP-DIST-agent-projections.md docs/capabilities/documents/CAP-DOCS-document-model.md docs/capabilities/delivery/CAP-DLV-proposal-planning.md specs/2026-12/20261207-moonshot-designer`
