---
id: PLAN-skillify-creation-and-learning
spec: SPEC-skillify-creation-and-learning
---

# Plan for `SPEC-skillify-creation-and-learning`

## 1. Constitution & Invariant Review

Read `PROP-skillify-creation-and-learning-target` §§1–3 for the approved replacement clauses and
`global/intent/skill-learning#priority` for the independent Knowledge decision.

| Criteria | Original clauses and effect |
| --- | --- |
| AC-01, AC-02, AC-03 | `CAP-DIST-essential-bundle#capture-timing`, `CAP-DIST-essential-bundle#repository-procedure`, `CAP-DIST-essential-bundle#first-capture`. Retain timing, broaden inputs and require evidence per step. |
| AC-04, AC-05 | `global/intent/essential-skill-invocation#priority`, `CAP-DIST-essential-bundle#active-use`, `CAP-DIST-essential-bundle#procedure-authority`, `CAP-DIST-essential-bundle#required-checks`. Preserve explicit use, lookup and checks regardless of consent. |
| AC-06 | `CAP-DIST-essential-bundle#independent-review`, `CAP-DIST-essential-bundle#experience-topic`, `CAP-DIST-essential-bundle#automatic-additions`, `CAP-DIST-essential-bundle#review-batch`, `ADR-knowledge-evidence-scope` §4. Limit automatic review to actual work with learning enabled. |
| AC-07, AC-08 | `CAP-DIST-essential-bundle#reuse`, `CAP-DIST-essential-bundle#approval`, `CAP-DIST-essential-bundle#source-edits`, `CAP-DIST-essential-bundle#repository-setup`, `CAP-DIST-essential-bundle#skill-verification`, `CAP-DIST-essential-bundle#report`. Retain source ownership and verify distribution independently. |

No conflict with accepted ADRs or architectural invariants. The user revises creation and review policy for new
skills in place. No exception to an invariant, dependency change or migration.

## 2. Architecture Overview & Impact

US-1 and US-2 share one explicit creator in the existing opt-in preset. Its router checks for matches and
distinguishes evidence before the learning question. Keep the common instructions together so an OFF copy
can omit the review section and invocation without losing lookup. This keeps one source of truth across
hosts at the cost of a source edit and sync to switch modes. See the [comparison](../../../docs/reference/materials/2026-12/20261230-skillify-creation-and-learning/creation-and-review.md).

- Design stays local to the skill text. No new format, runtime or feature edge under `ARCH-05-2-components`
  and `ARCH-05-1-containers`. Inspect the generated references and both reversals.
- Domain stays under `CAP-DOCS-documentation-ownership#knowledge-senses`. Check supplements reuse their sense.
- Operations stay in the existing setup guide. Exercise blocked sync and retry.
- Reflect behavior in `CAP-DIST-essential-bundle`, the human choice in `global/intent/skill-learning`
  and examples in the package README. No screen, command or API change.
- Reuse `packages/devkit-dist/tests/support/distsupport/guidance.py#assert_rule` and
  `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py#_skill` for integration checks.
  No new parsing or distribution helper is needed.

## 6. Verification & Test Plan

Run `uv run pytest bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py`. Compare the Planning baseline in the preserved comparison
with fresh, authorized projections built from the instructions. Treat conversational outcomes as walkthroughs.
Record setup and distribution apart from fixture evidence and untried real steps.

| Criteria | Observable checks |
| --- | --- |
| AC-01, AC-02, AC-03 | For each input with OFF and ON check conditions, comparisons, missing prerequisites, proposed timing method and zero claims from setup alone. Check empty input and failed evidence. |
| AC-04, AC-05 | Count prompts for prior choices, silence and unclear replies. Follow a context-dependent reset and required comparison even with lookup unavailable. Inspect OFF copies for review calls or dangling references. |
| AC-06 | Count reviews, supplements, writes and proposals at creation and use. Check overlapping reviews, missing authority, repeated evidence and declined reset removal. |
| AC-07 | Check an unselected match, refused and stale edits, preservation across upgrade and fresh use after both approved reversals. |
| AC-08 | Validate, plan, sync, check sync, compare receipt and host files, exercise local references and an unaffected case without the creator. Check retry after a block. |

Run `just lint-check`, `just check`, `just test-affected --base d118cace4f66517c4042994d06cd376517dd90f1` and its
`--tier e2e` selection, `just rules-check --ci --base d118cace4f66517c4042994d06cd376517dd90f1` and `uv run devkit sync --check`.
