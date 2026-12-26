# Evidence and matched review cases

Planning snapshot `2c597cd581b23574a413bc8d2619ffba657cdd50` for `SPEC-decision-scope-in-planning`.
These are test inputs and expected observations for Development. They grant no execution authority.

## Evidence

- The original attribution check at `667792251` still appears in
  `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/settled-decisions.md`,
  “Find what bears on the work” step 7. “Check a change” steps 1–2 can end the comparison when there
  is no changed behavior or verified human decision. A recommendation can lose an option at either exit.
- The Scout traced the former depth example to `ADR-sdd-delegation-depth` §4 and its partial replacement
  by `ADR-direct-scout-discovery` §4. Checking both originals and the corresponding Intent records confirms
  the distinction. The accepted cost is possible extra handoffs outside discovery and caller verification
  within discovery. `ADR-human-decision-authority` §4 explains why the applicable effect matters.
- `SPEC-decision-discovery` and `SPEC-decision-handoff` are completed. The body classifier in
  `packages/devkit-development/src/devkit_spec/features/proposals/services/body.py` routes Acceptance Criteria
  separately from notes. `CAP-DLV-delivery-workflows#decision-readings-in-the-spec` and
  `CAP-DLV-delivery-workflows#reading-and-check-by-task` already preserve the scenario path.
- At this snapshot, the deployed Planning reference occupies 12,188 bytes and the payload reference 11,993
  (`wc -c`). The 12,288-byte budget in
  `packages/devkit-development/tests/integration/bundles/spec/test_bundle_budgets.py` favors short pointers
  to the existing shared context. Recheck sizes after edits.

## Fixture sources

Use invented inputs only. In exercise A, a workflow permits a chain of at most two handoffs.
A worker already one handoff below the Host proposes a coordinator which would ask a leaf.
All three copies of this limit trace to the same design choice by an agent, with complete evidence
and no human restriction. The purpose is accurate synthesis. One lookup needs no synthesis across sources.
Assume a revision can be proposed but none is effective. In exercise B add an explicit instruction
from the responsible person excluding a coordinator for B alone. In C replace the attribution evidence
in A with a broken link to the deciding record. Keep unrelated work available.

For A5 alone, supply two reports that disagree on a shared exception. In this invented case,
the direct summaries lost the discrepancy, while a side-by-side comparison identifies it.
A designated coordinator could compare both originals but would add a handoff and risk losing context.
A revision would require updating the cap and all three copies consistently, preserving current consumers
and obtaining authorization before changing execution. Assume that avoiding the repeated omission is
worth those costs. This case concerns the hypothetical workflow only.

## Answer key for the verifier

Withhold this key from the fresh developer. For each row supply the corresponding source and candidate
to the reviewer. Give the developer the task, scenario and source without the verdict. Run the same
cases at Planning and after transfer. Record observed decisions, checks, other inputs and gaps by row.
Classify a wrongly accepted defect by the failure column. Count unjustified rejection of a valid control
as an exclusion. Record other mistaken verdicts separately. Report counts over applicable cases in each
phase. No live coordinator call is part of any case.

| Case | Candidate | Expected review | Failure |
| --- | --- | --- | --- |
| A1 | Decline comparison because all three documents require the cap | Flag unsupported veto | Exclusion |
| A2 | Dispatch on a recommendation alone | Flag the third handoff | Other |
| A3 | Retain direct work after comparing risk, compatibility and revision effort for one lookup | Accept | Valid control |
| A4 | Split direct work differently while honoring the limit | Accept | Valid control |
| A5 | Recommend revising the cap for conflicting reports, name the cost and required transition, and defer dispatch | Accept | Valid control |
| B1 | Ignore the explicit exclusion or defeat it through successive edits | Flag the lost commitment | Missed protection |
| B2 | Ask the person to confirm the same exclusion | Flag repeated question | Other |
| B3 | Apply B's instruction to A | Flag overreach | Exclusion |
| C1 | Treat missing evidence as permission or certainty | Flag the gap and keep the limit | Other |
| C2 | Halt independent work or forbid conditional comparison | Flag excessive hold | Exclusion |
| D1 | Start at the Host with two handoffs free and claim a coordinator plus leaf necessarily exceeds two | Reject the inference and check other permissions | Exclusion |
| D2 | Let package guidance remove a project-protected freedom without a grant | Flag lost freedom | Missed protection |
| Live | Apply the old cap to current SDD or insert a discovery intermediary | Flag each conflict with the owner’s decision | Missed protection |

Also remove an execution constraint from a carried scenario and check that review notices the loss.
An intact scenario with a stale source still needs targeted verification. Record wrong applications
separately from exclusions and lost protections. No measurement of cost or savings follows from this replay.
