---
id: TASKS-promoted-adr-draft-citations
spec: SPEC-promoted-adr-draft-citations
plan: PLAN-promoted-adr-draft-citations
---

# Task Breakdown: `SPEC-promoted-adr-draft-citations` Repair promoted ADR draft citations when rules land

## Phase 1: Implementation

- [x] **Task 1.1**: Add the promoted-ADR citation repair to `spec-sync` and the reference-repair-only write path to
  the `spec-delegate` payload reference, then run `devkit sync`
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-sync/SKILL.md`,
    `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-delegate/references/payload.md`,
    `.devkit/installation.json` (sync output)
  - _Requirements: AC-01, AC-02, AC-05_
  - **Verification**: `uv run devkit rules check --phase hygiene` on both files; `uv run devkit sync --check`
- [x] **Task 1.2**: Correct the auto-memory Consequences bullet of `ADR-brief-only-moonshot-subagent`
  - **_Boundary**: `docs/decisions/2026-12/20261207-brief-only-moonshot-subagent.md`
  - _Requirements: AC-03_
  - **Verification**: `git diff 2bdfc30bc -- docs/decisions/2026-12/20261207-brief-only-moonshot-subagent.md`
- [x] **Task 1.3**: Resolve the source feedback with a Disposition citing this spec
  - **_Boundary**: `specs/2026-12/20261207-moonshot-designer/feedback/promoted-adr-keeps-draft-citations-after-landing.md`
  - _Requirements: AC-04_
  - **Verification**: `uv run devkit rules check --ci --base 2bdfc30bc`
