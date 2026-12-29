---
id: PLAN-maintenance-findings
spec: SPEC-maintenance-findings
---

# Technical Plan: `SPEC-maintenance-findings` Apply the eleven maintenance sweep decisions

## 1. Constitution & Invariant Review

Read `MAT-maintenance-code-sweep` findings 1 and 6 for AC-01 with `CAP-HARN-shared-code#visibility` and
`ADR-shared-code-discovery`. For AC-02 read findings 2 and 3 with `CAP-DOCS-document-lookup#partial-selection`.
For AC-03 read findings 4, 5 and 11 and `CAP-DOCS-document-model#historical-documents`.
For AC-04 use finding 10 and `CAP-DLV-adaptive-kernel#context-staleness`. AC-05 follows findings 7–9,
`CAP-DOCS-document-model#memo-writes` and `CAP-GATE-commit-gates` section on per-clone overrides.
No ownership transfer under `INV-request-ownership` or new ADR. Preserve exclusions and error outcomes.
Only finding 1 changes the set of visible production results.

## 2. Architecture Overview & Impact

Use the existing rules dependency in `ARCH-05-2-components`. Use
`packages/devkit-agt/src/devkit_agt/features/rules/repositories/workspace/cache.py#WorkspaceCache.find_files`
for normal eligibility. Reuse
`packages/devkit-docs/src/devkit_docs/features/documents/repositories/choices.py#source` within one captured
snapshot. Keep path warnings, namespace visibility and mutable invariant links local to each selection.
Extend `packages/devkit-development/src/devkit_adaptive/utils/git.py#revision` by factoring out optional
resolution first. Keep required resolution as the public owner. Mark optional resolution because feature
authors can otherwise duplicate the Git parser. Use `libs/devkit-core/src/devkit_core/core/git.py#is_ancestor`
which already carries a marker. No new dependency, storage or operation. Tests use existing fixtures.

## 3. Component & Interface Design

Shared map resolves configuration through the existing workspace file list. Choices build the visible sources
lazily and isolate each reader. The CLI batch schema stays fixed. Adaptive keeps optional and raising adapters.
Update the shared visibility clause and the lookup use case in reconciliation. Gate and file-length guidance
retain their source owners. No domain concepts or deployment changes arise from local readers and assertions.

## 6. Verification & Test Plan

AC-01 compares individual and directory entries and a positive placement control. AC-02 compares mixed requests
against individual answers and the six-owner benchmark against the base. AC-03 checks exact objects with isolated
test replays. AC-04 exercises the context, boundary, plan and core Git suites plus paired revision probes.
AC-05 compares guidance against the gate loader, settings resolver and memo tests. Run the declared checks,
lint, types, affected tests and working-tree rules. Recheck the integrated revision locally.
