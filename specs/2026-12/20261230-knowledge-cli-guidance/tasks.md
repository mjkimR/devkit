---
id: TASKS-knowledge-cli-guidance
spec: SPEC-knowledge-cli-guidance
plan: PLAN-knowledge-cli-guidance
---

# Task Breakdown for `SPEC-knowledge-cli-guidance`

- [x] **Task 1** Pin combined citation resolution and ordinary Material memo behavior
  - **_Boundary**: `packages/devkit-docs/tests/integration/features/documents/test_knowledge_lookup.py`
  - _Requirements: AC-03_
  - **Verification** Run `uv run pytest packages/devkit-docs/tests/integration/features/documents/test_knowledge_lookup.py`.
- [x] **Task 2** Connect first lookup, source verification and installed consumer checks
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/AGENTS.md`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/knowledge-usage.md`, `packages/devkit-docs/tests/integration/bundles/docs/test_distribution.py`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/AGENTS.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/reference-first.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/roles/scout.md`, `packages/devkit-development/tests/integration/bundles/test_adaptive_dev.py`, `packages/devkit-development/tests/e2e/bundles/adaptive_dev/test_installed_consumer.py`, `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/subagents/scout.md`, `bundles/devkit-essential/tests/integration/bundles/essential/test_generic_subagents.py`, `packages/devkit-development/tests/support/spec_support/context_spans.tsv`, `packages/devkit-development/tests/support/spec_support/context_sources.py`, `docs/behavior/capabilities/documents/CAP-DOCS-docs-bundle.md`, `docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md`, `docs/behavior/capabilities/distribution/CAP-DIST-essential-bundle.md`, `docs/behavior/capabilities/distribution/CAP-DIST-agent-projections.md`, `docs/behavior/capabilities/documents/CAP-DOCS-document-lookup.md`, `docs/behavior/usecases/documents/UC-find-the-right-documents.md`, `docs/reference/development/reference/docs.md`, `.devkit/installation.json` (sync output)
  - _Requirements: AC-01, AC-02, AC-03_
  - **Verification** Run the installed distribution, generic Scout, Adaptive and context checks in the plan, then `just test-affected --base main --tier all -- -n 4`.
