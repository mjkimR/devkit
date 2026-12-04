---
id: TASKS-unmerged-proposal-rejection
spec: SPEC-unmerged-proposal-rejection
plan: PLAN-unmerged-proposal-rejection
---

# Task Breakdown: `SPEC-unmerged-proposal-rejection` Reject a proposal without merging its Planning branch

## Phase 1: devkit-spec

- [x] **Task 1.1**: Message, `[FIX]` and docstring text of the hygiene warning, the accept, attach, Backlog and supersede refusals and the scaffolded proposal, with their tests
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/base/errors.py`, `packages/devkit-spec/src/devkit_spec/features/governance/usecases/hygiene.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/`, `packages/devkit-spec/src/devkit_spec/features/delivery/usecases/attach.py`, `packages/devkit-spec/tests/`
  - _Requirements: AC-04, AC-05, AC-06, AC-07_
  - **Verification**: `uv run pytest packages/devkit-spec/tests/integration/features/governance/test_hygiene.py packages/devkit-spec/tests/integration/features/proposals packages/devkit-spec/tests/integration/features/delivery/test_attach.py`
- [x] **Task 1.2**: Spec bundle guidance: `sdd-proposal` Gate rules, proposal template, `spec` references, `spec-next` and the `feedback-hygiene` playbook, with the guidance test
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/`, `packages/devkit-spec/tests/integration/bundles/spec/`, `.devkit/installation.json` (sync output)
  - _Requirements: AC-03, AC-07_
  - **Verification**: `uv run pytest packages/devkit-spec/tests/integration/bundles/spec && uv run devkit sync --check`

## Phase 2: Living Spec and open proposals

- [x] **Task 2.1**: The capability and use case changes of the target blueprint and the proposals README
  - **_Boundary**: `docs/capabilities/delivery/`, `docs/usecases/delivery/`, `docs/capabilities/documents/CAP-DOCS-document-model.md`, `docs/capabilities/harness/CAP-HARN-agent-guidance.md`, `docs/proposals/README.md`
  - _Requirements: AC-01, AC-02, AC-08_
  - **Verification**: `uv run devkit rules check --ci --base bd4a544f6`
- [x] **Task 2.2**: The Lifecycle "On rejection" line of every open proposal
  - **_Boundary**: `docs/proposals/`
  - _Requirements: AC-08_
  - **Verification**: `git diff bd4a544f6 -- docs/proposals/`
