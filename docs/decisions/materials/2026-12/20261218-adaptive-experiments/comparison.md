# Evidence and choice of experiment guidance

Source snapshot `5426466681ae906516f09503e5a2a6c88542f503`. The status change since
`e70ed145874c54c24132b2623e8e02bf220353a3` leaves the evidence below unchanged.

| Option | Evidence | Consequence |
| --- | --- | --- |
| Keep only the repair trigger | `CAP-DLV-adaptive-development#no-progress-diagnosis`, line 173 | Repeated failure can redirect work. A passing command can still miss its objective. |
| Extend the evidence reference | `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/skills/adaptive-dev/SKILL.md:35` already routes implementation to `references/evidence-and-iteration.md:3-17,26-28`. `UC-advance-an-idea` lines 36–39 select, execute and verify. | One decision point serves both straightforward edits and a trial that changes direction. |
| Add a separate record or research phase | `CAP-DLV-adaptive-development#useful-recovery-facts` line 174 and the same skill's `references/current-context.md:17-19,23-29` already keep retry conditions. `ADR-adaptive-development-and-research` lines 290–301 and 349 keep product notes local and standalone research explicit. | A second record duplicates facts on each resume. A fixed phase cannot respond to a late finding by itself. |

Keep one owner for the method. Keep current recovery facts, including owner, source, reason,
surviving hypothesis, retry condition and next action. The scout confirmed this path.
Discarded trials warrant no product documents under
`CAP-DLV-adaptive-development#batch-current-state-documents`.

## Example comparison for Development

Use a controlled fixture with the original search behavior available by disabling the candidate
in the same checkout. Use an independently specified expected match set including a nested rule.
Compare whole-command time including setup on the same inputs and environment, alternating the
baseline and candidate within the trial bound. If ordinary run variation masks the difference,
report uncertainty. A lost match disqualifies the candidate at any speed. If the baseline cannot
run, give the observed absolute outcome without claiming a relative gain.

A public implementation may suggest a mechanism worth testing locally. Compare the local version,
permitted reuse and doing nothing on the same workload. Prefer the least costly maintainable
choice among verified equivalents. Keep the incumbent if no benefit justifies replacement.
If the source or licence cannot be established, leave reuse out and test an independent local
approach within authority. No third-party project, speedup or licensing conclusion was evaluated here.

## Structural check

A search of architecture for adaptive development, experiments, upstream evidence and open-source
reuse located the relevant ownership and deployment constraints in `ARCH-05-1-containers` lines
191–195, `ARCH-05-2-components` lines 86–106 and 168–170 and `ARCH-07-deployment` lines 233–240.
The bundle keeps its existing package, dependencies, opt-in deployment, independent research assets,
project-owned context and document maintenance. No new feature edge, command or automated scorer
is required. The existing `packages/devkit-adaptive/tests/support/adaptive_behavior_scorer.py:1-31`
covers combined checks and interrupted writers. The proposed walkthroughs need direct observations.
