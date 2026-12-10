---
id: FB-moonshot-adopted-count-timing
title: The moonshot material's adopted count is pending until the fold even when Planning already adopted a divergence
scope: repo
kind: question
category: other
target: the spec skill's references/planning.md (moonshot material line)
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-08
---

# [FB-moonshot-adopted-count-timing] The moonshot material's adopted count is pending until the fold even when Planning already adopted a divergence

This is an instruction-wording ambiguity in a Planning reference, not a spec document.

## 1. Friction / Question (friction, question)

- **Context**: Writing the moonshot material of a first Planning turn. One divergence was genuinely better and blocked
  by no rule, so it became a Planning decision in the same turn. Two other divergences were raised as questions.
- **Expectation**: The final line `divergences <n>, raised <m>, adopted <k>` defines `<k>` unambiguously.
- **Actual**: `<k>` "reads `pending` until the answers fold and `0` when `<m>` is `0`". It does not say whether a
  divergence adopted directly as a Planning decision counts in `<k>` now, or whether `<k>` counts only raised
  divergences the user later adopts.
- **Workaround (or Interpretation Chosen)**: Wrote `adopted pending`, and named the directly adopted divergence in the
  classification table and the proposal's Planning decisions. The fold turn sets `<k>` to the direct adoptions plus
  the user's adoptions.
- **Suggestion**: State whether `<k>` includes Planning-decision adoptions, and whether those may be counted before
  the fold. For example: "`<k>` counts adoptions of every route; write `<direct>+pending` while raised ones are open".

## Evidence

```text
planning.md step 3, moonshot bullet: "<k> reads `pending` until the answers fold and `0` when <m> is `0`;
set it in the material at the fold, the acceptance or the return for decomposition."
MAT-orchestration-guidance-moonshot: divergence 8 adopted as a Planning decision; divergences 4 and 12 raised.
```

- **Disposition**: dev-spec-guidance-hygiene (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/planning.md`): the moonshot material's `<k>` counts every adopted divergence, Planning decisions included, written `<direct>+pending` while raised divergences are open and set to the total at the fold, acceptance or return for decomposition; verified by review of the diff.
