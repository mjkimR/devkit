---
id: TASKS-knowledge-english-queries
spec: SPEC-knowledge-english-queries
plan: PLAN-knowledge-english-queries
---

# Task Breakdown for `SPEC-knowledge-english-queries`

## Implementation

- [ ] **Task 1**: Align the shared search guidance, projections and installed contract tests.
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/AGENTS.md`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/knowledge-usage.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/AGENTS.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/roles/scout.md`, `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/subagents/scout.md`, `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/kit-docs-enrich/references/devkit.md`, `packages/devkit-docs/tests/integration/bundles/docs/test_distribution.py`, `packages/devkit-development/tests/integration/bundles/test_adaptive_dev.py`, `packages/devkit-development/tests/e2e/bundles/adaptive_dev/test_installed_consumer.py`, `bundles/devkit-essential/tests/integration/bundles/essential/test_generic_subagents.py`, `packages/devkit-development/tests/support/spec_support/context_spans.tsv`, `.devkit/installation.json` (sync output), `docs/behavior/capabilities/documents/CAP-DOCS-docs-bundle.md`, `docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md`, `docs/behavior/usecases/documents/UC-find-the-right-documents.md`, `docs/reference/development/reference/docs.md`, `docs/direction/intents/search/english-search.md`, `docs/direction/decisions/2026-12/20261230-knowledge-english-queries.md`
  - _Requirements: AC-01, AC-02, AC-03_
  - **Verification**: Run the docs distribution, Adaptive guidance, generic subagent and installed consumer tests and the development context model.
