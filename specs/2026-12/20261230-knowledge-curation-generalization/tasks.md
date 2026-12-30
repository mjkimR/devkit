---
id: TASKS-knowledge-curation-generalization
spec: SPEC-knowledge-curation-generalization
plan: PLAN-knowledge-curation-generalization
---

# Task Breakdown for `SPEC-knowledge-curation-generalization`

## Phase 1: Shared guidance and consumers

- [x] **Task 1**: Route requested or explicitly enabled curation through shared evidence, authority and retrieval checks.
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/AGENTS.md`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/knowledge-writing.md`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/knowledge-usage.md`, `packages/devkit-docs/tests/integration/bundles/docs/test_distribution.py`, `docs/behavior/capabilities/documents/CAP-DOCS-docs-bundle.md`, `docs/reference/development/reference/docs.md`, `docs/direction/intents/documents/docs-knowledge.md`, `.devkit/installation.json` (sync output)
  - _Requirements: AC-01, AC-02, AC-03, AC-04_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/integration/bundles/docs/test_distribution.py`
- [x] **Task 2**: Keep SDD and Adaptive lookup read-only unless curation is requested or explicitly enabled.
  - **_Boundary**: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/AGENTS.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/reference-first.md`, `packages/devkit-development/tests/integration/bundles/test_adaptive_dev.py`, `packages/devkit-development/tests/integration/bundles/test_context_sources.py`, `packages/devkit-development/tests/support/spec_support/context_sources.py`, `packages/devkit-development/tests/support/spec_support/context_spans.tsv`, `packages/devkit-development/tests/e2e/bundles/adaptive_dev/test_installed_consumer.py`, `docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md` (scope extension: Reflect the shared finding trigger in CAP-HARN-agent-guidance#knowledge-cue)
  - _Requirements: AC-01, AC-04_
  - **Verification**: `uv run pytest packages/devkit-development/tests/integration/bundles/test_adaptive_dev.py`
- [x] **Task 3**: Route Skillify through the common criteria while preserving consent.
  - **_Boundary**: `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/kit-skillify/`, `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py`, `docs/behavior/capabilities/distribution/CAP-DIST-essential-bundle.md`
  - _Requirements: AC-02, AC-03, AC-04, AC-05_
  - **Verification**: `uv run pytest bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py`
- [x] **Task 4**: Expose the explicit Knowledge skill for conversation experience and designated Materials.
  - **_Boundary**: `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/kit-knowledge/`, `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/bundle.toml`, `bundles/devkit-essential/tests/integration/bundles/essential/`, `bundles/devkit-essential/README.md`, `guides/install/bundle-recommendations.md`, `docs/system/architecture/ARCH-05-1-containers.md`, `docs/system/architecture/ARCH-05-2-components.md`, `docs/behavior/capabilities/distribution/CAP-DIST-essential-bundle.md`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-06_
  - **Verification**: `uv run pytest bundles/devkit-essential/tests/integration/bundles/essential`
