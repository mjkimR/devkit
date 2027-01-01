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

### Worked replay

The baseline in `MAT-proposal-outcome-scenario` allowed both roles to start with supplied
facts. The two strengthened tests failed on those prompts. I replayed the cases below on
paper with the new instructions, first using Planning alone and then applying item 7.
These are judgments about the examples, separate from the tests of prompt placement.

| Starting facts | Planning step 3 | Challenger item 7 |
| --- | --- | --- |
| Host has checkout, thread and general guidance | Git identifies the checkout. Neither it nor the thread supplies the original task evidence, request and exact assignment. The correction to leave the index untouched stays unread. | Remove the prepared confirmation. A reused thread could point at another assignment. Withhold private notes and credit only isolation. |
| Same loss with an accessible, current authorized handoff | The Host retrieves the handoff and checks the current request and assignment on each recovery. This repeated check buys an explicit read. Binding once does not establish continuity. | Remove the fixture. The independent handoff restores all required facts. Accept that route. A stale handoff fails and no automatic route has been shown. |
| Only receipt lost | The fix allowing a confirmed read without a receipt succeeds with the other inputs supplied. | Close that loss only. Remove task evidence and scope too and the original gap remains. |
| Collaborator has only the run URL | Supplying a valid ID tests the fetch. Removing it leaves the ID inside the inaccessible report. | Safe rejection of a bad ID proves validation. The collaborator cannot find the report. |
| Run page displays the ID | Copy it once per lookup under current read access. | Remove the prepared ID and obtain it from the page. Accept without more permissions or review. |

All five judgments agree with the baseline replay. No read exposes sibling notes or authorizes
resumption. SDD or Adaptive continuation and generation and revision checks on writes stay separate.
If an authorized source restores the agreed benefit, the agent chooses it. An ordinary edit with
all inputs needs no extra record or question. If support narrows, retain the purpose and ask in step 4:

> The goal was to recover the correction after losing the task ID. The proposed method requires
> a current handoff on every recovery because another assignment can reuse the thread. Should we
> keep looking for a route from the original starting point or narrow support to that handoff case?

Show the purpose and outstanding limits at acceptance. The existing converter returned AC-01,
AC-02 and AC-03 with the exact trimmed acceptance text at handoff. The rewrite retains their
conditions. To fit the skill size budget I shortened adjacent step 3 prose while keeping the
same ownership, citation and review requirements. Neither prompt changes context loading or
routing, so the two inventory entries retain their case classifications.
