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
US-2 and US-3. Use a single project-steering.md under the shared context directory. A separate file keeps settled decisions within its 12 KiB budget. Route each entry directly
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

## 7. Walkthrough and measurement

Read the synchronized assets with the two active topics from the Planning spike in an ignored fixture.
The direct files were README.md (keyboard) and z-price.md (total before payment). A retired topic was
historical. The cart subdirectory was outside the full read.

- AC-01. The four lookup routes selected the same sources and passages with and without a headerless
  goal, including an invalid refinement. A package adoption was needed to exercise both refinements.
  Root and package context JSON stayed identical when project and package topics were added.
- AC-02. In the Planning entry shared by Host and worker, both bodies preceded the first option.
  The direct specification and a repair reopening public behavior followed the same sequence.
  First option after the last topic: a keyboard-operable review step showing the total before payment.
  A settled typo repair needed no topic. The early Scout and brief-only alternative routes stayed separate.
- AC-03. For both validated Adaptive routes, read both before the representative check. For reduced
  abandonment, provisional success was more completed checkouts with keyboard access and the total visible.
  First trial: show the total on the review step. On transfer a fresh designer needs both bodies again
  before proposing an earlier display. A settled implementer needs only governing constraints.
  In either brief a governing README.md travels by its absolute fixture path and the agent returns conflicts.
  An unrelated wish for paperless receipts imposes no new condition.
- AC-04. Replayed the preserved spike at this implementation against its zero-byte disabled baseline.
  Same-context repeat, routine fix and newly opened design added 82 (two bodies total), 0 and 82 bytes.
  Loss, edit, removal and addition yielded 164, 127, 82 and 98 total bytes (four, three, two and three bodies).
  These are UTF-8 payloads, excluding freshness checks. With an inaccessible topic, hold the checkout
  design with an authorized reader and continue the independent typo fix. With a protected guest checkout
  and a goal favoring accounts, keep guest checkout and offer sign-in, citing the original protection
  under `CAP-DOCS-documentation-ownership#protected-changes`. Deletion alone releases no commitment.

This was a manual walkthrough of the installed entries and a controlled replay, not telemetry from
independent user sessions. The fixture measures input volume only.
