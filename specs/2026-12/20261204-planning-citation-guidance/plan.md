---
id: PLAN-planning-citation-guidance
spec: SPEC-planning-citation-guidance
---

# Technical Plan: `SPEC-planning-citation-guidance` Planning guidance for decisions no question carried and citations of a dependency still in Planning

## 1. Architecture Overview & Impact

- Target Area: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/planning.md` and
  the delivery capabilities.
- Wording only: no code, CLI, schema or rule change. No `MUST` in `docs/architecture/` changes, so no ADR is needed.
- Design, domain and operations: unaffected. The change edits Planning guidance text and two capability statements;
  it adds no component, domain term or operational procedure.

## 2. Component Breakdown & Interface Contracts

| Component | Change | AC |
| --- | --- | --- |
| `planning.md` opening paragraph | The missing-ID refresh problem names the step 3 exception. | AC-02 |
| `planning.md` step 2 | New item: a `Decision needed:` finding settled without a worker question gets no `answer` envelope; the resolving `reverify` summary and the next `worker` summary name the decision. | AC-01 |
| `planning.md` step 3 | New item after the planned-rule citation bullet: cite a `depends_on` proposal still in Planning by its ID plus a short description until it hands off; the `challenger` reverify bullet refers to step 2 for both settling forms. | AC-01, AC-02 |
| `CAP-DLV-delivery-roles` §4.1.2 | The citation exception beside "hides missing IDs in prose". | AC-03 |
| `CAP-DLV-workflow-envelopes` §1.1 | One sentence naming the finding decision as direction without an `answer` envelope. | AC-03 |
| `test_planning_citation_guidance.py` (new) | `assert_rule` checks of both planning.md items. | AC-04 |
| `devkit sync` outputs | The managed copy of `planning.md` and `.devkit/installation.json`. | AC-04 |

## 3. Verification & Test Plan

- `uv run pytest packages/devkit-spec/tests/integration/bundles/spec/test_planning_citation_guidance.py packages/devkit-spec/tests/integration/bundles/spec/test_record_gaps_procedure.py`
- `uv run devkit sync --check`
- `uv run devkit rules check --ci --base c4f84c8f9`
- `just test-affected --base c4f84c8f9`
- `git diff --check`
