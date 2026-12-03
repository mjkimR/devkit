---
id: TASKS-proposal-lifecycle-capability-split
spec: SPEC-proposal-lifecycle-capability-split
plan: PLAN-proposal-lifecycle-capability-split
---

# Task Breakdown: `SPEC-proposal-lifecycle-capability-split` Split CAP-DLV-proposal-lifecycle into single-capability documents

## Phase 1: Split

- [ ] **Task 1.1**: Rename the document to CAP-DLV-proposal-handoff and move the authoring and acceptance text into
  two new capabilities, deleting the approach precondition section
  - **_Boundary**: `docs/capabilities/delivery/CAP-DLV-proposal-lifecycle.md`, `docs/capabilities/delivery/CAP-DLV-proposal-handoff.md`, `docs/capabilities/delivery/CAP-DLV-proposal-acceptance.md`, `docs/capabilities/delivery/CAP-DLV-proposal-authoring.md`
  - _Requirements: AC-01, AC-02, AC-03, AC-04_
  - **Verification**: `uv run devkit docs resolve CAP-DLV-proposal-lifecycle`; the line-coverage probe under `scratch/dev/`

## Phase 2: References

- [ ] **Task 2.1**: Repoint inbound references in current documents (`devkit rules fix` plus the manual repoints of
  the blueprint §1.3)
  - **_Boundary**: `docs/capabilities/`, `docs/designs/delivery/DESIGN-proposal-handoff/`, `docs/domain/delivery/`, `docs/usecases/delivery/UC-plan-and-hand-off-a-proposal.md`, `docs/decisions/2026-10/20261022-document-id-aliases.md`, `docs/decisions/2026-11/20261102-proposal-handoff.md`, `docs/decisions/2026-11/20261104-namespace-milestone-roots.md`, `docs/decisions/2026-11/20261110-partial-supersession-statements.md`, `docs/decisions/2026-11/20261117-frontmatter-only-decision-status.md`, `specs/2026-11/feedback/20261113-integration-prune-without-proposal.md`, `specs/2026-11/20261116-formal-document-templates/feedback/handoff-skeleton-keeps-proposal-boundary.md`, `specs/2026-11/20261117-handoff-sibling-alias-rewrite/feedback/refs-rewritten-notice-docstring.md`, `specs/2026-11/20261116-formal-docs-feedback-handoff/feedback/proposal-lifecycle-capability-holds-mechanism-detail.md`, `specs/2026-11/20261117-adr-body-metadata-removal/feedback/handoff-leaves-stale-sibling-proposal-aliases.md`
  - _Requirements: AC-04, AC-05, AC-06_
  - **Verification**: `uv run devkit docs refs CAP-DLV-proposal-lifecycle --direction in -n 0`; `uv run devkit rules check`
