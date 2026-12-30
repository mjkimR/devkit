---
id: PLAN-docs-enrich-decision-first
spec: SPEC-docs-enrich-decision-first
---

# Technical plan for `SPEC-docs-enrich-decision-first`

## 1. Constitution & Invariant Review

No conflicts with accepted decisions. The approved change replaces the review default and the inline evidence
requirement in `CAP-DIST-essential-bundle` while preserving the rule IDs and existing edit authority.
No invariant or adoption change requires an ADR.

| Scenario | Read before editing |
| --- | --- |
| AC-01 | `global/intent/documentation-drift` Priority and Ask first, `ADR-reconcile-settled-intent` §4 and `CAP-DIST-essential-bundle#human-choices` |
| AC-02 | `global/intent/human-interaction` Priority and Left open, `ADR-direct-user-replies` §4 and `CAP-DIST-essential-bundle#useful-changes` |
| AC-03 | `CAP-DOCS-documentation-ownership#reasons-to-ask` and `ADR-intent-sources` §4 |
| AC-04 | `CAP-DIST-essential-bundle#edit-authority`, `CAP-DIST-essential-bundle#evidence-refresh` and `CAP-DIST-essential-bundle#reader-verification` |
| AC-05 | `CAP-DIST-essential-bundle#reader-evidence`, `CAP-DIST-essential-bundle#proposal-challenge` and `CAP-DIST-essential-bundle#self-contained-skills` |
| AC-06 | `CAP-DIST-essential-bundle#documentation-review-entry`, `global/intent/essential-skill-invocation` Priority and Left open, `global/intent/docs-knowledge` Priority and `CAP-DOCS-docs-bundle#knowledge-cue` |

## 2. Architecture Overview & Impact

The skill, guide, tests and capability match the Planning baseline at `27e4c92b`.
The architecture search for the skill, documentation review, explicit invocation, ranked groups and skills preset
found unchanged content placement in `ARCH-05-1-containers` and `ARCH-05-2-components`.
Playbook invocation in `ARCH-08-2-resource-taxonomy` applies to a different entry.

- US-1. Resolve focus before discovery in step 1. Keep the existing conditional lookup guide.
  Limit sources by relevance so a decision in a different document kind remains verifiable.
- US-2. Classify findings in step 2, preserve challenge in step 3 and split the reply from its supporting
  evidence in step 4. Keep stable numbers so exclusions survive detail requests. Apply grants in step 5.
- Design. `CAP-DIST-essential-bundle` owns the reply and scope contract. No new storage or schema.
  Compare the skill against `PROP-docs-enrich-decision-first-target` and the scenarios below.
- Domain. Attribution and curation retain their existing meanings under `CAP-DOCS-documentation-ownership`
  and `CAP-DOCS-docs-bundle`. Check the candidate restrictions in step 2.
- Operations. Update README examples and check sync. Preset selection and installation in `ARCH-07-deployment`
  stay unchanged. No migration, incident routing, new use case or screen.
- Reuse `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py#_skill` and
  `packages/devkit-dist/tests/support/distsupport/guidance.py#assert_rule` for block checks resilient to line wrapping.
  Publish the draft rules alongside their contract markers so strict collection can resolve them.

## 6. Verification & Test Plan

Run `uv run pytest bundles/devkit-essential/tests` and walk the six scenarios against the actual text.
Compare default details per fix and unclear-focus behavior with the Planning record. Report static evidence separately.

| Scenario | Check |
| --- | --- |
| AC-01 | Two fixes together, defect separate, one question. Hold unsupported edits. |
| AC-02 | Keep the question among five groups, disclose the omitted fix and expand only item 2. |
| AC-03 | Compare cases, consequences and supported advice. No judgment request for settled fixes. |
| AC-04 | Verify five selection outcomes, prior grant limits, refresh, preservation and repeat lookup. |
| AC-05 | Trace conditional tooling, challenge fallback and a brief scoped empty result with limits. |
| AC-06 | Check both forms, clear and unclear inputs with and without a signal, and read-only Knowledge. |

Run `uv run devkit sync`, `uv run devkit sync --check`, `uv run devkit rules check`, `just lint-check`,
`just check` and `just test-affected --base 6609e864187a15dd97fc262f7c15927455416863 --tier all -- -n 4`.
