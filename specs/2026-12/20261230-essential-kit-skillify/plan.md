---
id: PLAN-essential-kit-skillify
spec: SPEC-essential-kit-skillify
---

# Technical plan for `SPEC-essential-kit-skillify`

## 1. Constitution & Invariant Review

No conflict. Recheck the following sources before editing. The handoff at 437ca5029 retains the
Planning baseline for the existing Essential skill set and repository bundle installation.
No new runtime, migration, blanket permission or exception to standalone operation is needed.
Conditional use of tools supplied by the consumer follows the existing conditional check.

| Scenario | Original clause |
| --- | --- |
| AC-01 | global/intent/essential-skill-invocation#priority, `CAP-DIST-essential-bundle#skills-preset`, `CAP-DIST-essential-bundle#self-contained-skills` and `ADR-essential-delegation-package` §4 |
| AC-02, AC-04, AC-06 | `SPEC-essential-kit-skillify` §5 and global/intent/skill-learning in `PROP-essential-kit-skillify-target` §3 |
| AC-03, AC-07 | global/intent/standalone-distribution#priority and `CAP-DIST-in-repo-bundles` §§2–4 |
| AC-05, AC-08 | `ADR-knowledge-evidence-scope` §4, global/intent/docs-knowledge#priority, `CAP-DOCS-document-model#evidence-coverage` and §5 of the spec |

## 2. Architecture Overview & Impact

Ship a content-only router and conditional setup reference. Carry the reusable evidence criteria
and the caller’s separate review instructions into each local skill so later runs need no creator.
Use the installed knowledge-usage and knowledge-writing instructions for sense and evidence rules.
Reuse the preset and global sync tests and `distsupport.guidance#assert_rule` for instruction checks.
No production helper or feature edge is needed.

Update the opt-in lists in `ARCH-05-1-containers` and `ARCH-05-2-components`.
The manifest and the local projection test cover selection. `DOMAIN-bundle-selection-and-installation`
keeps its asset and receipt identity. No transaction or journal changes affect
`DESIGN-distribution-file-directory-replacement`. Check interrupted setup and retrieval against
`OPS-distribution-sync` and `OPS-search-mode-and-model-routing` without changing recovery or routing.
`CAP-DIST-essential-bundle` owns the behavior. Record the user's recurring decision in global/intent/skill-learning.

## 5. Error Handling & Edge Cases

Keep observations in conversation until checks finish. Preserve the main result on refused or stale
changes. Report a failed lookup, unwritable source or failed sync independently of completed work.

## 6. Verification & Test Plan

- AC-01, AC-03. Run the Essential integration tests on default, local and isolated global selections.
  Compare the default and opt-in projections on the same build.
- AC-02, AC-03, AC-07. Exercise capture on fixture regeneration with no setup and a local provider.
  Validate a minimal package, selection, receipt and actual projection. Inspect partial setup and collisions.
- AC-04, AC-06. Give fresh readers only the local projection. Check the version choice, stale cache reset
  and fixture comparison after refusal. Check an independent approval, stale input and quiet repetition.
- AC-05, AC-08. Verify a different caller's supplement, duplicate, conflict and read-only outcomes.
  Check alternate wording and exact entry resolution separately, including a broken key.
- Run `uv run devkit sync --check`, `just lint-check`, `just check`, `just test-affected --base 016848b5e1932e5055c87a5d99c2b5901c1a1720`
  and `just rules-check --ci --base 016848b5e1932e5055c87a5d99c2b5901c1a1720`.
