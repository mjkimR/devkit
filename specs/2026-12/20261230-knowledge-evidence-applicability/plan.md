---
id: PLAN-knowledge-evidence-applicability
spec: SPEC-knowledge-evidence-applicability
---


# Technical Plan: `SPEC-knowledge-evidence-applicability` Assess evidence and applicability before reusing a Knowledge claim

## 1. Constitution & Invariant Review

No conflicts or new ADR. For AC-01 through AC-04 apply `global/intent/docs-knowledge` Priority and
`ADR-knowledge-evidence-scope` §4 across both origins and workflows.

- AC-01 follows `CAP-DOCS-document-model#evidence-coverage` and `CAP-DOCS-docs-bundle#curation-eligibility`.
- AC-02 preserves `CAP-DOCS-docs-bundle#curation-decisions`, `CAP-DOCS-docs-bundle#incomplete-curation`
  and `CAP-DOCS-docs-bundle#additive-updates`.
- AC-03 follows `CAP-DOCS-docs-bundle#source-applicability`, `CAP-DOCS-documentation-ownership#adoption-boundary`
  and `global/intent/adaptive-evidence` Left open.
- AC-04 preserves `CAP-DOCS-docs-bundle#knowledge-cue` and `CAP-DOCS-docs-bundle#evidence-gaps`.
- AC-05 follows the user's verification instruction and `CAP-DOCS-invariant-models#inputs`.

## 2. Architecture Overview & Impact

At handoff 6b3ee8864 the source guidance and distribution test still match the desk comparison in
`docs/reference/materials/2026-12/20261230-knowledge-evidence-applicability/comparison.md`.
Keep the two rules from `PROP-knowledge-evidence-applicability-target` together in `CAP-DOCS-docs-bundle`
§3.2 with contract markers in the existing docs-only installation test.

- US-1 (AC-01, AC-02) uses a conditional cue in the Knowledge template across types. The claim verification
  step of `knowledge-writing` owns comparisons, strength, missing measures and separate limits.
  Brief prose keeps definitions short while preserving the actual baseline.
- US-2 (AC-03, AC-04) uses one worked example in `knowledge-usage` to make the difference between
  a measured benefit and a feasible choice visible. Keep predictions in the task response.
- Domain stays with `CAP-DOCS-documentation-ownership#knowledge-senses`. AC-01 keeps one sense even
  with multiple conclusions. Design stays with the five-cell row under `CAP-DOCS-document-model#evidence-coverage`
  (AC-04). Operations keep the evidence gap and incomplete curation routes above (AC-02, AC-04).
- Architecture references to Knowledge, curation, effectiveness or applicability in `ARCH-05-1-containers`
  and `ARCH-05-2-components` concern skill placement or SDD ownership. Neither changes. No new dependency,
  setup step, CLI, migration or change to `UC-adopt-in-an-existing-repository`.

## 6. Verification & Test Plan

Extend `packages/devkit-docs/tests/integration/bundles/docs/test_distribution.py` using its existing
`atlas` fixture and `assert_rule`. Run it with `uv run pytest` and independently review the installed text.

- AC-01 checks the clause, definition and successful run against the conditional prompt and separate limits.
- AC-02 checks both retrieval measures, timing gap, contrary trial and all three edit outcomes.
- AC-03 compares the Planning desk cases with the installed guidance. Look for the actual alternative,
  both missing outcomes, positive and unknown objectives, and no implied trial or adoption.
- AC-04 checks both origins, unchanged older rows and read-only reuse. Run `uv run devkit rules check`.

Run `uv run devkit sync --check`, `just lint-check`, `just check` and
`just test-affected --base 6609e864187a15dd97fc262f7c15927455416863 --tier all -- -n 4`.
These checks establish guidance coverage. Reader reliability remains unmeasured.

### Installed consumer coverage

The Host added the three affected lines of `packages/devkit-development/tests/support/spec_support/context_spans.tsv`
to Task 1.1 after the installed consumer and source inventory rejected stale checksums. The inventory verifies
the complete normalized text of both instructions and `CAP-DOCS-docs-bundle`. Review the three changes against
the mapped cases in `INV-development-context-verification` before refreshing only those checksums.

In the model, `Expected.tla` still requires the reference for a trial or delegated trial. `Delivery.tla`
still reads it through Method. Clear choices and verification keep their existing routes. Authoring,
planning, Scout, handoff, resume and typo cases retain their inputs. The extra questions apply inside
the existing passage check and introduce no read prerequisite, experiment or curation trigger.
Check source coverage, model witnesses and the installed wheel under the affected selection.

For AC-05, compare the module docstring of `context_sources.py` with `CAP-DOCS-invariant-models#inputs`
and `DESIGN-invariant-model-record`. Check the syntax tree outside the docstring for equality.
Repeat the source inventory, model coverage and installed wheel tests. Reuse the full run for unchanged code.
The user limited this clarification to the instructions for maintainers. The manifest, covered invariant,
model files, checker pin and modeled reads stay unchanged.
