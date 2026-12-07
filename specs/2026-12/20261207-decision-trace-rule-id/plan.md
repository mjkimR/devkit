---
id: PLAN-decision-trace-rule-id
spec: SPEC-decision-trace-rule-id
---

# Technical Plan: `SPEC-decision-trace-rule-id` Cite rules by ID in the decision-writing trace example

## 1. Constitution & Invariant Review

None. The change aligns the docs bundle's decision guidance with the rule-citation form its `capability-writing`
instruction already requires; no ADR, architecture constraint or capability rule changes. No capability under
`docs/capabilities/documents/` restates the trace example: `devkit docs search` and `rg 'decision-writing'` over
`docs/capabilities/documents/` find none.

## 2. Architecture Overview & Impact

- Target Area: the `docs` bundle source in `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/`.
- `instructions/decision-writing.md` (AC-01): the Decision Outcome Clauses example becomes
  "Exports write UTF-8. → `CAP-<AREA>-<slug>#<rule-slug>` (MUST)." The surrounding directive ("the backticked ID,
  the section or rule that holds it and the keyword that document uses") stays: the rule ID names the rule. The
  instruction adds no restated `capability-writing` directive; the example carries the form and `capability-writing`
  owns the rule.
- `templates/decision.md` (AC-02): the scaffold line becomes
  "- <declarative clause>. → `CAP-<AREA>-<slug>#<rule-slug>` (<MUST|SHOULD|MAY>)" and the comment names the rule ID
  for a capability rule, never its number, and `ARCH-<id>` with its section for an architecture document. Reason:
  the old `<section or rule>` placeholder after the capability ID produces "rule 3" citations, the same defect.
- Projection (AC-03): `uv run devkit sync` rewrites the ignored projected copies
  `.devkit/managed/docs/instructions/decision-writing.md` and `.devkit/managed/docs/templates/decision.md` and records
  their hashes in the tracked `.devkit/installation.json`.
- Pinning test (AC-03): `packages/devkit-spec/tests/integration/bundles/spec/test_writing_guidance.py`
  (`test_the_decision_guide_and_template_mark_normative_outcome_clauses`) pins both the old example and the old
  scaffold line; its two assertions change to the rule-ID form, each with a guard against a number citation. No test under `packages/devkit-docs/tests/` pins the
  changed text.
- Living Spec: `CAP-HARN-agent-guidance` summarizes the trace generically as "`→ <ID> <section or rule>
  (<keyword>)`"; a rule ID is an `<ID>`, so the summary stays true and is not edited.
- No new persisted format, identity derivation, ordering or code. Design, domain and operations documents are
  unaffected: the change is two lines of bundle guidance text with no runtime behavior.

## 3. Verification & Test Plan

- AC-01: `rg -n 'rule [0-9]' packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/decision-writing.md`
  exits `1`; the pinned assertion in `test_writing_guidance.py` checks the new example.
- AC-02: the pinned scaffold assertion in `test_writing_guidance.py` checks the new trace line; the existing
  `` `arch-<id>` `` and "rationale clause carries no trace" assertions still pass.
- AC-03: `uv run devkit sync` then `uv run devkit sync --check` exits `0`;
  `uv run pytest packages/devkit-spec/tests/integration/bundles/spec/test_writing_guidance.py packages/devkit-docs/tests/integration/bundles/docs`
  passes.
- Repository checks: `just lint-check`, `just check`, `just test-affected --base f35befc09`,
  `uv run devkit rules check --ci --base f35befc09` and
  `uv run devkit rules check --phase hygiene` on both changed bundle files.
