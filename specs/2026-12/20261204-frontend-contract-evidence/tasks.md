---
id: TASKS-frontend-contract-evidence
spec: SPEC-frontend-contract-evidence
plan: PLAN-frontend-contract-evidence
---

# Task Breakdown: `SPEC-frontend-contract-evidence` Contract evidence from frontend tests

## Phase 1: Evidence sources in devkit-docs

- [x] **Task 1.1**: `[tool.docs]` evidence table shape, source entries, source runs, validation, merge and
  `EVIDENCE_SOURCE_FAILED`, with `source` in the report and the `show` degradation, with unit, integration and e2e
  tests
  - **_Boundary**: packages/devkit-docs/src/devkit_docs/, packages/devkit-docs/tests/, packages/devkit-docs/README.md
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06_
  - **Verification**: `uv run pytest packages/devkit-docs/tests -q -k "evidence or config or sources"`

## Phase 2: Viewer evidence source

- [x] **Task 2.1**: Vitest writer, declared strict rule-ID tags, `scripts/viewer.sh contract-index`, the rule-ID
  tags on the viewer tests and the repository configuration
  - **_Boundary**: packages/devkit-viewer/frontend/, scripts/viewer.sh, .devkit/config.toml, `docs/development/reference/viewer.md` (scope extension: restates the just viewer contract-index command and the worktree setup this task adds, CAP-VIEW-repository-viewer#frontend-evidence-source)
  - _Requirements: AC-07, AC-08, AC-09, AC-10, AC-11_
  - **Verification**: `bash scripts/viewer.sh test && bash scripts/viewer.sh lint && bash scripts/viewer.sh check && uv run devkit docs evidence CAP-VIEW-repository-viewer --limit 0`

## Phase 3: Guidance and reference documents

- [x] **Task 3.1**: Collection codes in the reconcile reviewer and spec-sync guidance, and the reference documents
  that name evidence sources
  - **_Boundary**: packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/reconcile-reviewer.md, packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-sync/SKILL.md, docs/capabilities/documents/, docs/capabilities/viewer/CAP-VIEW-repository-viewer.md, docs/architecture/ARCH-05-2-components.md, guides/INSTALL_GUIDE.md, `.devkit/installation.json` (sync output), `packages/devkit-spec/tests/integration/bundles/spec/test_formal_doc_checkpoints_guidance.py` (scope extension: test mirror of the spec-sync and reconcile-reviewer guidance whose collection codes and coverage fix AC-12 changes)
  - _Requirements: AC-12_
  - **Verification**: `uv run devkit sync --check && uv run devkit rules check`
