---
id: PLAN-lean-doc-guidance
spec: SPEC-lean-doc-guidance
---

# Technical Plan for `SPEC-lean-doc-guidance`

## 1. Constitution & Invariant Review

No conflict. `ADR-usecases-replace-stories` keeps step-keyed extensions, guarantees and reciprocal capability
links. `CAP-DOCS-documentation-ownership` already assigns one owner to each guarantee. Preserve its fact-type
table. Follow `ADR-writing-and-terminology-guidance` by placing each criterion in the instruction that needs it.

## 2. Architecture Overview & Impact

Use the existing on-demand instructions of `CAP-DOCS-docs-bundle` under `ARCH-08-2-resource-taxonomy`.
Load the authoring context and apply `agent-asset-writing` before editing.

- **US-1, AC-01 and AC-02**. Explain goal selection in `usecase-writing` and the distinction between a
  supported promise and an implementation observation in `capability-writing`. Direct readers to the existing
  owner for details. Keep any shared ownership or linking clarification in `living-spec-writing`.
- **US-2, AC-03**. In `usecase-writing`, group examples only where the caller observes the same outcome and
  takes the same action. Preserve keyed branches, their codes and the guarantees on failure.
- **Both stories, AC-04**. Adjust conflicting template prompts and seed guidance at source. Keep diagrams
  optional when handoffs benefit from illustration. Refresh the installation receipt through sync. Existing
  project-owned files stay in place.

The architecture search for use cases and writing instructions found actor-goal ownership, instruction loading
and application-layer boundaries. The edits preserve all three. The Markdown prompts introduce no mechanism or
stored format for design, no new domain identity and no recovery procedure for operations.

## 3. Verification & Test Plan

Walk through AC-01 to AC-03 with the shipped instructions. Check AC-04 against the templates and seed READMEs.
Run `uv run pytest packages/devkit-docs/tests/integration/bundles/docs/` to check the asset contracts.
Run `uv run devkit sync --check`, `uv run devkit rules check`, `just lint-check`, `just check` and
`just test-affected` on the resulting change.
