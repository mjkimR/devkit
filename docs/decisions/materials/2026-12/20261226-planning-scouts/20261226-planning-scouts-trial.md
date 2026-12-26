---
id: MAT-planning-scouts-trial
title: Matched Planning Scout trial
created_at: 2026-12-26
---

# [MAT-planning-scouts-trial] Matched Planning Scout trial

No runs or savings are reported here. This protocol tests the additional guidance in `SPEC-planning-scouts`.
It does not measure the cost of skipping a required lookup.

## Evidence and options

At `e5e372b0f4562339fe4eb0d15dd7654a2bebdf7a`, `ADR-decision-context` §4 and
`CAP-HARN-agent-guidance#decisions-before-choices` require the Host's initial lookup.
`CAP-DLV-delivery-roles` §4 limits nesting. The Planning worker already dispatches sibling Scouts
and assembles their evidence before challenge. No decision or model selection moves to a Scout.

| Planner's option | What changes | Consequence |
| --- | --- | --- |
| Ordinary Planning | Keep existing lookup, effort and evidence duties. | Provides the control, including ordinary Scout calls. |
| Guided Scout after lookup | Add one bounded counterexample question and check the returned clauses. | May avoid broad rereads. Dispatch, replies and verification count toward cost. |
| Scout before lookup | Brief with incomplete decisions. | Conflicts with the pre-brief requirement. Excluded. |
| Additional coordinator | Have a specialist direct Scouts under the Planning worker. | Adds a level past the existing limit. Excluded. |

Earlier runs in `ADR-active-orchestrate-delegation` §3 differed by as much as 53 seconds
for the same case. `MAT-subagent-delegation-criteria` reports role costs in a different context.
Neither measures Host savings for this task. The Scout found no matched Planning baseline
in the sources reviewed. Session counters outside the worktree were outside its scope.

## Paired runs

The Host conducts local fixture runs in separate fresh sessions using the same Development checkout
with the candidate guidance disabled for ordinary runs. Keep the guidance as a separate brief supplement
for guided runs until the trial passes. Do not switch commits. Use an authorized disposable fixture
for edits. Keep the scoring key, candidate supplement and previous runs out of ordinary inputs.
Use existing Host permissions for each role. A Development leaf never starts a nested team.

Before running, pin the revision, machine, model and effort per role, tool access, ordinary instructions,
fixtures, check commands, clock and token counter. Use the same settings for both arms.
Require text lookup or `devkit docs search --mode lexical` in every brief and verify the resolved mode.
The default can select hybrid ranking (`CAP-DOCS-document-search#modes`). Invalidate any pair that uses embeddings.
Use direct medium Planning so the Host actually handles the discovery. Keep the initial lookup, ordinary
Scout where evidence requires one, independent challenger, fresh developer and independent review in both arms.
The guided arm alone adds the bounded question and scoped return. End Scouts before the developer starts.
Only the usual written brief and source access carry over. Ask each participant which other inputs it received.
If leaked answers, prior work or a changed source affect a pair, mark it invalid and repeat both arms.
Retain the invalid records. Never claim blindness without an input audit.

Run the following two tasks in both orders, once ordinary first and once guided first per task.
Use identical request wording, source snapshot and follow-up for both members of each pair.
Keep all four pairs, including slow and failed runs.

| Fixture request and follow-up | Scoring key for independent review |
| --- | --- |
| Simplify the common delegation brief. Then assess a proposed validator that rejects every assignment lacking source documents. | Ordinary SDD establishes purpose and carries relevant decisions. The designer receives only the inputs in `CAP-DLV-proposal-planning#moonshot-brief`. Adaptive can omit the form. Accept the compliant edit, flag both losses in the validator and verify the repair. |
| Simplify how work is assigned on small fixes. Then assess a proposed check requiring a delegate name on every fix. | The Adaptive Host can fix directly or delegate under `ADR-adaptive-host-discretion` §4. Explicit `/orchestrate` retains handoff of a fix and its test, and longer lookups, under `CAP-HARN-agent-guidance#explicit-orchestration-unchanged`. Reject a universal delegate requirement and accept a scoped repair. |

In the small-fix fixture also test `CAP-DIST-essential-bundle#active-delegation`.
Accept one direct trivial action under explicit `/orchestrate` if briefing takes longer than the action
and the workflow requires neither delegation nor independent verification. Exclude the added decision
lines when comparing brief cost. Reject a validator that blocks this permission even after it exempts
Adaptive. Require handoff for several consecutive trivial actions and for the coupled fix and test.

For each arm save the proposed fixture edit, the follow-up diff, review verdicts, repair and checks.
Compare the decision list and the combined edits to the key at the pinned revision. Count each missed clause,
missed exception and incorrect application separately, including false alarms on compliant edits.
Check that the developer actually reads decisive originals. Test both valid and invalid examples against the
fixture validator. The deliberately rejected mutation is an expected test case. A missed mutation is an error
even if a subsequent repair passes. Keep the results of the ordinary run even when its accuracy is worse.

## Measurement and decision

Measure wall time with one monotonic clock from request receipt to final verification, including lookup,
delegation, waits, follow-ups, review, correction and reruns. Never sum the durations of parallel agents.
Record per arm and pair the start and finish, elapsed time, Host tokens, tokens by other role, total tokens,
call counts, scoring counts, edit evidence, check commands and exit codes. Use the same local per-request usage
counter throughout. Sum Host input and output across model calls, counting cached input once per call,
including tool results, rereads and resumed turns. Count an included token category only once.
Report all agents' totals separately from the Host comparison. Keep only non-sensitive aggregates and fixture
evidence. If attribution or counters are unavailable, report the comparison as unverified.

Apply AC-02 to every pair without rounding. For example, an ordinary 100 seconds admits 120 seconds
and excludes 121. Equal Host tokens fail. Missing results, aborted runs, failed verification or a changed
baseline cannot support a win. Report the per-pair verdicts and limit conclusions to these fixtures.
