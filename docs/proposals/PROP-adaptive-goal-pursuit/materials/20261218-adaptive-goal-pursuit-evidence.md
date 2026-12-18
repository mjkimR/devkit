---
id: MAT-adaptive-goal-pursuit-evidence
title: Compare entry choices and replay a misleading lookup
created_at: 2026-12-18
---

# [MAT-adaptive-goal-pursuit-evidence] Compare entry choices and replay a misleading lookup

Source `9bf233cd61c5abc8f2cf5018da411b03df041386`. Paths below the skill refer to
`packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/skills/adaptive-dev/`.

## Entry comparison

The skill already covers fixes and incomplete ideas, checks the approach and extensions, and continues useful work
(`SKILL.md:3–4,12–25,42–45`). Discovery picks a narrow first version and reopens invalidated questions
(`references/discovery.md:3–12`). The gap is how to decide that the work has met the request, especially for
one batch. `CAP-DLV-adaptive-development#whole-sequence-review` already covers the last batch of a sequence.

Planning compared the following routes by tracing the same two requests. These are design walkthroughs.
No installed agent performance or user discovery rate was measured.

| Route | Correct one misspelling in the usage example | Make this repository easier to navigate | Cost and risk |
| --- | --- | --- | --- |
| Existing guidance unchanged | Correct it, check the example and apply existing checks. | Try one narrow lookup flow and continue useful actions. No rule says what a changed measure proves against the original request. | Lowest edit cost. A faster wrong answer can still be presented as progress. |
| Extend the existing entry | Same steps, zero extra prompts or records. | Use representative lookups, reject incorrect hits, try a different route and verify the retained result. | One routing distinction and conditional detail in existing references. Reversible within the bundle. |
| Additional explicit skill forwarding to the same coordinator | Same fix at the original entry. | Explicit invocation signals commitment, but the plain request still needs the same distinction at the original entry. | Additional asset, invocation and selection tests. Duplicating the decision creates a second owner. Forwarding alone gives the same behavior. |

The second route wins even if a separate entry were available. It covers the plain request with one decision
and preserves `CAP-DLV-adaptive-development` §1. Reconsider a shortcut if actual requests show a recurring
need to override the interpretation of scope.

## Qualitative check without a prior benchmark

Task for a maintainer: find the Python owner of the required heading `Next useful action`.
The answer must identify the model that defines the headings. On the source above, from the repository root,
I ran the following queries.

```sh
git grep -n 'Next useful action' -- packages/devkit-adaptive/src
git grep -n 'Next useful action' -- packages/devkit-adaptive/src | head -1
git grep -n 'Next useful action' -- packages/devkit-adaptive/src | grep '/models/'
```

The full list contained `references/current-context.md:13`, the current-context template at line 38 and
`packages/devkit-adaptive/src/devkit_adaptive/features/context/models/headings.py:18`.
Showing only the first hit reduced three results to one but lost the owner. Filtering for models returned
one correct result. A second task guards against generalizing that filter. Running
`git grep -n -F 'class Resolve' -- packages/devkit-adaptive/src` found
`ResolveExtensionsUseCase` in `features/extensions/usecases/resolve.py:29`, outside the model directory.
A model-only filter would lose it. Check both intended answers before comparing speed or effort.
These observations establish correctness for these lookups only. They establish no time gain.

## Resume test for Development

Run G3 in `PROP-adaptive-goal-pursuit` using the same lookups and a simulated paid-run counter.
Run one returns the wrong first hit. Run two verifies a local alternative on both tasks. Pause there.
Write the following facts under existing headings. Use actual revision IDs for the test artifacts.

| Heading | Facts for the resumed Host |
| --- | --- |
| Goal and intended usage | Find both owners correctly with less lookup effort. |
| Retained decisions and current choices | The user settled local-only indexing. A pending exception for remote indexing would affect upload alone. |
| Run and verify | Identify the best verified local revision, its two inputs, commands and correct answers. The first-hit shortcut lost the model owner. |
| In flight | Distinguish any unfinished work and its owner from that revision. Preserve the ordinary source line and sequence pointer where applicable. |
| Open questions and limitations | Two of five paid runs consumed, three available. The remote exception remains unanswered. |
| Next useful action | Recheck changed lookup inputs locally before evaluating a further candidate. |

Change one lookup input. Give a fresh Host only the project and current context. Verify it identifies
the retained revision and three remaining runs, rechecks the affected lookup without charge, keeps
the settled answer and continues local work without uploading or repeating the interview.
Do not count the stale lookup as verified on the new input. Keep failed attempts only while relevant
to recovery (`references/current-context.md:3–29`).
