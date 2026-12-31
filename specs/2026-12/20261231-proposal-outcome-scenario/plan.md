---
id: PLAN-proposal-outcome-scenario
spec: SPEC-proposal-outcome-scenario
---

# Checking a proposal from the caller’s starting point

## 1. Constitution & Invariant Review

For AC-01, AC-02 and AC-03 of `SPEC-proposal-outcome-scenario`, read Priority and Left open in
`global/intent/agent-autonomy` and `global/intent/human-interaction`, and `ADR-delegated-work-control`
§4 before editing. Extra checking effort is acceptable. Agents choose the method and presentation.
The user decides a different purpose in the existing question round
(`CAP-DLV-proposal-planning#purpose-change`). Preserve both acceptance paths
(`CAP-DLV-proposal-planning#purpose-shown-at-acceptance`) and Adaptive discretion.
`ADR-bidirectional-planning-criticism` §4 keeps evidence and severity rules intact.
The two drafts in `PROP-proposal-outcome-scenario-target` refine existing obligations under their
current IDs. No conflict or new ADR.

## 2. Architecture Overview & Impact

- US-1 and US-3. Extend Planning step 3 before questions. Trace one existing acceptance scenario
  when the caller may lack a prerequisite. Test whether a fallback delivers the benefit at its
  recurring cost. Recheck the original loss after a fix. Keep step 5 at every effort.
- US-2. Extend Challenger item 7. Independently withhold unavailable inputs and distinguish
  protection from success. An author-only change would still let review close the wrong case.
- Use `packages/devkit-dist/tests/support/distsupport/guidance.py#assert_rule` in both existing
  tests. Check placement and meaning together. Refresh only the two reviewed guidance fingerprints.
- Architecture search for Challenger, proposal purpose, purpose comparison and acceptance scenario
  located the read-only role and envelope ownership in `ARCH-04-1-ecosystem-boundaries`. No writer,
  dependency or runtime changes. Domain states in `INV-request-ownership` §1 stay intact.
  Design stays with `CAP-DLV-proposal-handoff` §4.2 because it already carries acceptance text.
  Operations keep the same findings and questions in `UC-plan-and-hand-off-a-proposal`.
  Verify these limits by comparing the diff with the two prompts at `33403099d`.

## 6. Verification & Test Plan

Use the worked Planning baseline in `MAT-proposal-outcome-scenario` and repeat the same examples
under the changed prompts. Report the inferences each instruction requires, without claims about
live hosts or how frequently reviewers miss a gap.

- AC-01. Withhold the task and scope, restore them via a current handoff, then vary only receipt loss
  and reassignment. Compare protection, first useful read, repeated cost and authority to resume.
- AC-02. Vary whether the read-only run page supplies the report ID. Accept only the reachable lookup.
- AC-03. Replay both as author and under item 7. Compare the repaired and original cases and the
  user question for a narrower result. Check an ordinary edit needs nothing extra.
  Compare `carry_proposal_body` and `ensure_ac_ids` on the accepted proposal at `5d257de90` with
  the handoff at `33403099d`, then check the rewritten criteria against those originals.
- Run both contract tests, guidance inventory, proposal handoff E2E, `just lint-check`, `just check`,
  `just test-affected --base 5d257de90b6ee349167e0e52967c226bfe974fca`, bundle sync and rules checks.
