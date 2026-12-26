---
id: PLAN-decision-lookup-accuracy
spec: SPEC-decision-lookup-accuracy
---

# [PLAN-decision-lookup-accuracy] Keep decision lookup accurate

## 1. Constitution & Invariant Review

No conflict. Implement `SPEC-decision-lookup-accuracy` under `ADR-invariant-documents` and
`CAP-DOCS-document-lookup#partial-selection`. Listing claims nothing under `INV-request-ownership`.
The architecture search for invariants, entrypoints, quick references and choices found no required
change to dependency edges or the advisory channels of `ARCH-08-1-agent-output`.

## 2. Architecture Overview & Impact

- AC-01 and AC-04. Validate the follower and each typed target before using the adoption traversal.
  Keep invalid links available for scoped diagnostics without letting them grant a choice. Use
  `models/ids.py#kind_of` for document kind and `services/choices.py#ChoiceReader.resolve` for visible
  owners and aliases. Preserve path-based invariant discovery in `repositories/choices.py#source`.
  Keep diagnostics separate from declaration errors so independent claims survive.
- AC-02. Add the two exact bundle source paths to the entrypoints of `CAP-DLV-backlog-and-milestones`
  and `CAP-DLV-proposal-planning`. Use `usecases/owners.py#EntrypointOwnersUseCase` unchanged.
- AC-03. Add the project Intent glob to `quick_references`. Use the existing reference rule because
  these records have no document ID and the rule already checks rule fragments and ADRs.
  Reading the project config in the citation test adds it to the list of affected tests.
  Keep the selector unchanged and verify both config readers in its existing E2E assertion.

No migration. The locator, declaration format and passage identity in `DESIGN-choice-identity` are
unchanged. No domain term or request state changes. The existing advisory and reference findings
route repairs to the same authors, with no operations or recovery change.

## 5. Error Handling & Edge Cases

Keep `DOCS_CHOICES_INCOMPLETE` and strict exit 1 for invalid entries. Compare indexed links to
`docs show`. Continue to accept explicit links to features and valid unindexed direction records.

## 6. Verification & Test Plan

Run the integration tests in the checklist before and after the fix. Compare both source lookups and
follow the resulting capabilities with `docs show`. Check both real Intent records with `devkit rules check`.
Run `just lint-check`, `just check`, `just test-affected` across all tiers, sync and CI rule checks.
