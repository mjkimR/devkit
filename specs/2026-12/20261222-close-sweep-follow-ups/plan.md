---
id: PLAN-close-sweep-follow-ups
spec: SPEC-close-sweep-follow-ups
---

# Technical Plan: `SPEC-close-sweep-follow-ups` Close the small code sweep findings and open feedback

## 1. Constitution & Invariant Review

None. No accepted decision changes. One new feature edge: `devkit_spec` governance reads `devkit_agt.features.workflow`, as
four other features of the package do.

## 2. Architecture Overview & Impact

- `devkit-spec`: handoff rollback, plan acceptance check, policy inspection, implementer payload guide.
- `devkit-agt`: exports the existing `parse_record`.
- `devkit-docs`: package exports, one help text for `--history`, writing instructions.
- `devkit-adaptive`: one routing clause leaves the constitution, because the pointer beside it states it.
- Viewer frontend, with a rebuilt `static/`.

Living Spec: `CAP-DLV-proposal-planning#roll-back-a-failed-write` names an interrupt, `DESIGN-proposal-handoff` follows,
`CAP-DOCS-document-lookup` names the errors that a reduced hop keeps and `ARCH-05-1-containers` lists `devkit_adaptive`.

## 3. Component & Interface Design

- **Rollback**: the write block of the handoff catches `BaseException`, restores and removes, and re-raises anything that is no
  `Exception`. A rename is recorded before it runs, so the rollback can tell a finished move from one that never started.
- **Plan acceptance**: `_approval` keeps its own record order, sequence and authority checks and calls `parse_record` for fields.

## 4. Storage & State Management

None.

## 5. Error Handling & Edge Cases

- A rollback after an interrupt that leaves something logs it and still raises the interrupt.

## 6. Verification & Test Plan

`just lint-check`, `just check`, `uv run devkit rules check`, `just test-affected` with its E2E tier and the viewer commands.
Direct mode. One independent code review and one reconcile review at effort `medium`.
