---
id: PLAN-challenger-and-planning-direction-balance
spec: SPEC-challenger-and-planning-direction-balance
---

# Technical Plan: `SPEC-challenger-and-planning-direction-balance` Overhaul Challenger and Balance Planning Direction Criteria

## 1. Constitution & Invariant Review

- `ADR-bidirectional-planning-criticism` (accepted at handoff) records the direction and supersedes in part
  `ADR-brief-only-moonshot-subagent`; that ADR already carries its "Superseded in part by" line, so no further ADR is
  needed. `ADR-review-loop` keeps one Planning `P1` definition: the declared-supersession sentence refines how a
  `challenger` grades a declared change and leaves the undeclared case of the Planning `P1` row intact.
  `ADR-moonshot-design-plus-ideas` keeps its divergence classes.
- `CAP-DLV-proposal-planning#divergence-routing` changes by its accepted replacement draft; the rule name and ID
  stay. `CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor` keeps its per-kind `P1` wording:
  a declared supersession whose planned transition holds is no conflicting design.
- Bundle self-containment (`agent-asset-writing`): the `docs` and `deep-research` edits cite no other bundle and no
  repository document ID; the `spec` edits cite only the bundle's own references by managed path or relative link.
- No architecture invariant changes (`ARCH-04-1-ecosystem-boundaries` names `challenger` only as a read-only
  support role). Conflicts: none.

## 2. Architecture Overview & Impact

- Target Area: `docs/capabilities/delivery/`
- Target Docs Blueprint: `PROP-challenger-and-planning-direction-balance-target` (Living Spec targets for this plan and reconcile.md)

Only bundle guidance text, its guidance tests and the Living Spec change; no Python under
`packages/devkit-spec/src/devkit_spec/features/` parses challenger items, lens names or severity text.

| Component | Change | AC |
| --- | --- | --- |
| `spec` bundle `roles/challenger.md` | purpose line; item 1 two-sided proportionality; item 2 reversibility and retired complexity; item 4 undeclared versus declared conflicts; item 6 a silent cost-now versus cost-later choice; recommendation and Return lines; citation of `direction-axes.md` at every effort | AC-01 |
| `skills/spec/references/direction-axes.md` (new) | the three axes, the closed evidence rule and the meaning of "better"; linked from `skills/spec/SKILL.md.jinja` | AC-02 |
| `skills/spec/references/review-loop.md` | Planning `P1` cell names an undeclared conflict; one sentence below the table grades a declared supersession | AC-03 |
| `skills/spec/references/lens-fan-out.md` | `necessity` lens description only | AC-04 |
| `skills/spec/references/planning.md` | divergence routing "better" by the reference, tradeoff question, ranked decision, minimal and target options | AC-05 |
| `skills/spec/references/worker-records.md` | section 2 sentence: who answers a `Direction tradeoff:` question and the `plan-accept` hold | AC-06 |
| `docs` bundle `instructions/decision-writing.md` | Context, Decision Drivers and Considered Options prompts | AC-07 |
| `deep-research` bundle `skills/discovery/SKILL.md`, `roles/idea-challenger.md` | minimal versus target premise contrast, symmetric check | AC-08 |
| Living Spec, ADR traces, projections | seven rules, trace rewrite, `uv run devkit sync` | AC-09 |

Byte headroom: `planning.md` is 11,075 bytes against the 12,288 limit, so the axes and the evidence list live in the
new reference and `planning.md` gains only short routing, question and option sentences.

Design, domain and operations: unaffected. No `DESIGN-`, `DOMAIN-` or `OPS-` document describes challenger criteria,
Planning severity or divergence routing (`rg -il challenger docs/designs docs/domain docs/operations` returns
nothing); the statement owners are the four capabilities above and the new bundle reference.

### Planned Boundaries:
- `capabilities/delivery/`
- `capabilities/harness/`
- `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/`
- `packages/devkit-spec/tests/integration/bundles/spec/`
- `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/`
- `packages/devkit-docs/tests/integration/bundles/docs/`
- `packages/devkit-catalog/src/devkit_catalog/deep_research/bundle/`
- `packages/devkit-catalog/tests/integration/bundles/`
- `docs/decisions/2026-12/20261207-brief-only-moonshot-subagent.md`
- `docs/decisions/2026-12/20261209-bidirectional-planning-criticism.md`

### Excluded Boundaries:
- `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/subagents/moonshot.md`
- `packages/devkit-spec/src/devkit_spec/features/`

## 3. Component & Interface Design

The new reference is the single owner of the axes; every other asset cites it:

```text
skills/spec/SKILL.md.jinja ──link──> references/direction-axes.md  (axes, evidence rule, "better")
references/planning.md     ──link──> references/direction-axes.md
roles/challenger.md        ──path──> .devkit/managed/spec/skills/spec/references/direction-axes.md
references/review-loop.md        owns severity (declared-supersession sentence)
references/lens-fan-out.md       owns the lens sets (necessity lens text)
references/worker-records.md §2  owns the `by` values (a Direction tradeoff answer is `user`)
```

Question title format (question text, not an envelope field): `Direction tradeoff: <subject>`.

## 5. Error Handling & Edge Cases

- A Planning turn with no axis at stake with evidence: no tradeoff question and no minimal/target pair (Non-Goal 2).
- A `Direction tradeoff:` question open under `plan-accept = "auto"`: the existing unanswered-question hold applies;
  the Host never answers it as `by: host`.
- A return to Backlog for decomposition closes it with `choice: null`, as every open question.
- `moonshot` unsupported: the runner's own minimal and target options, never `moonshot` designs.

## 6. Verification & Test Plan

- Guidance tests (strengthened, none weakened):
  - `packages/devkit-spec/tests/integration/bundles/spec/test_role_contracts.py` (AC-01)
  - `packages/devkit-spec/tests/integration/bundles/spec/test_planning_citation_guidance.py` (AC-02, AC-05, AC-06)
  - `packages/devkit-spec/tests/integration/bundles/spec/test_effort_procedure.py` (AC-03)
  - `packages/devkit-spec/tests/integration/bundles/spec/test_review_fanout_guidance.py` (AC-04)
  - `packages/devkit-spec/tests/integration/bundles/spec/test_answer_decider_guidance.py` and
    `packages/devkit-spec/tests/integration/bundles/spec/test_bundle_budgets.py` (unchanged, must pass)
  - `packages/devkit-docs/tests/integration/bundles/docs/test_writing_guidance.py` and
    `packages/devkit-docs/tests/integration/bundles/docs/test_decision_template.py` (AC-07)
  - `packages/devkit-catalog/tests/integration/bundles/test_deep_research.py` (AC-08)
- Project checks: `uv run ruff check` and `uv run ruff format --check` on touched Python, the type checks of
  `docs/development/setup.md`, `just test-affected` (keeping its `mode=full` fallback), `uv run devkit sync --check`
  and `uv run devkit rules check` (AC-09).
- Self-containment: `rg -n '\b(ADR|PADR|CAP|UC|UX|ARCH|SPEC|PROP|MS|MAT|FB)-[A-Za-z0-9]'` over each edited bundle file
  reports only placeholders and examples.
