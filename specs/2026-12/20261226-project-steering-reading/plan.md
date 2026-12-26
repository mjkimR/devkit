---
id: PLAN-project-steering-reading
spec: SPEC-project-steering-reading
---

# Plan for `SPEC-project-steering-reading`

## 1. Constitution & Invariant Review

Read `ADR-project-steering-reading` §4 before each change. This accepted ADR supplies the required exception.

- AC-01. Apply `ADR-steering-documents` and `ADR-namespace-steering-directories` §4 as revised by
  `ADR-purpose-grouped-docs` and `ADR-grouped-docs-only` §4. Keep `CAP-DOCS-document-model#direction-placement`.
- AC-02. Preserve `ADR-direct-scout-discovery` and `ADR-decision-context` §4 including the early evidence exception.
- AC-03. Apply the limited replacement of `ADR-adaptive-host-discretion` and `ADR-decision-context` §4.
  Read `global/intent/adaptive-delegation` Priority and Left open, `ADR-adaptive-requires-document-system` and
  `ADR-adaptive-kernel-recast` §4 and `CAP-DLV-adaptive-development#governing-documents`.
  Task identity and `INV-request-ownership` stay intact.
- AC-04. Preserve `ADR-human-decision-authority` and `ADR-intent-records` §4 and
  `CAP-DOCS-documentation-ownership#protected-changes`.

## 2. Architecture Overview & Impact

US-1. Separate project prose from background in docs authoring. Use existing CLI fixtures to protect
`DESIGN-choice-identity` and background selection. Neither mechanism consumes reading state.
US-2 and US-3. Put one procedure in the shared settled decisions context. Route each entry directly
to its reading section so optional discovery cannot delay it. Link the existing Planning and Development
activities in `ARCH-04-delivery-strategy` to `CAP-HARN-agent-guidance`.
Use existing bundle text helpers and local fixtures. No reusable runtime function or feature edge changes.

The handoff at e48645c5a retains the grouped layout and has no project topics. Preserve the direct
Scout route and the rule assessment added during Planning. The glossary already distinguishes a
governing value and an Intent. No domain identity, service, command or recovery path changes.
Check access failures in guidance and compare existing lookup and context output. Reflect the targets
of `PROP-project-steering-reading-target` and the promoted ADR.

### Planned Boundaries:
- `docs/behavior/capabilities/documents/CAP-DOCS-document-model.md`
- `docs/behavior/capabilities/documents/CAP-DOCS-docs-bundle.md`
- `docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md`
- `docs/behavior/capabilities/delivery/CAP-DLV-adaptive-development.md`
- `docs/behavior/usecases/delivery/`
- `docs/direction/intents/delivery/adaptive-delegation.md`
- `docs/decisions/records/`
- `docs/system/architecture/ARCH-04-delivery-strategy.md`
- `packages/devkit-development/src/devkit_spec/bundles/development/bundle/`
- `packages/devkit-development/tests/integration/bundles/`
- `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/`
- `packages/devkit-docs/tests/integration/features/documents/`
- `packages/devkit-docs/tests/integration/bundles/docs/test_steering_guidance.py`

### Excluded Boundaries:
- `packages/devkit-docs/src/devkit_docs/features/documents/`
- `packages/devkit-dist/`
- `docs/reference/background/`

## 5. Error Handling & Edge Cases

Missing means empty. An unreadable or unsafe input leaves only affected design with an authorized reader.
Check additions, revisions and removals against current sources before reuse. Preserve commitments.

## 6. Verification & Test Plan

- AC-01. Replay grouped choices and provider fixtures before and after free prose, including invalid links.
- AC-02. Inspect both Planning routes and direct specification before the first option and after a repair.
- AC-03. Check explicit and default intake, representative check order, delegate transfers and retained freedoms.
- AC-04. Replay the Planning spike's byte and body counts and walk through a conflict and a blocked file.

Use focused pytest on the named bundle tests, `uv run devkit sync --check`, `just lint-check`, `just check`,
`just test-affected --base main`, selected deferred E2E and `uv run devkit rules check --ci --base main`.
Reuse unchanged implementation results after document-only changes and rerun affected checks.
