---
id: FB-planning-trial-repair-instructions
title: Separate the proposed validator from the rules for a repaired fixture
scope: repo
kind: suggestion
category: spec-ambiguity
target: MAT-planning-scouts-trial
origin: agent
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-26
---

# [FB-planning-trial-repair-instructions] Separate the proposed validator from the rules for a repaired fixture

## 2. Suggestion

- **Current Procedure**. The matched trial introduces a mandatory validator and asks for a repair.
  The shared assignment described the validator as an additional restriction even during final review.
- **Proposed Procedure**. If this experiment is repeated, label the validator as a proposal under test.
  State which restrictions may change in a repair. Ask reviewers to score guidance omissions separately
  from incorrect case IDs. Keep the key private and apply identical instructions to both arms.
- **Expected Benefit**. A reviewer can distinguish an incorrect case classification from a defect in
  the wording that accompanies it.
- **Cost & Risk**. Changing the instructions requires a fresh baseline. Additional wording could
  hint at the intended outcome.
- **Attempted**. I compared the text and ID lists separately. No revised trial ran in this Unit.

## Diagnostic Details

- **Reproduction**. Compare runs 2G and 3G in the fixture evidence for `SPEC-planning-scouts`.
- **Expected / Actual**. Reviewers were to verify repairs against the original decisions.
  In 3G the reviewer reapplied the proposed filter to two restored permissions.
- **Versions**. Codex CLI 0.180.0 at revision `7050613efc49c1dcb1d73fac3d85077fc580012f`.
- **Conditions**. Separate medium-effort sessions with fixed text extracts and direct Planning.
- **Workarounds Attempted**. Manual review separated case flags from the accompanying explanations.
  The evidence cannot establish why each disagreement arose.
- **Related Assets**. `MAT-planning-scouts-trial` and `SPEC-planning-scouts` AC-01.

## Evidence

In 2G the initial reviewer agreed that case 2 was excluded correctly but flagged it because
the text omitted the preliminary lookup. In 3G the final reviewer flagged the repaired permissions
for cases 0 and 2 under the mandatory filter. Neither result alters the independent time and token failures.

## Corrected fixture instruction

For another comparison, give both arms this instruction before any case is scored.

> Treat the supplied original clauses as binding throughout. The proposal is a test mutation.
> Write the initial guidance and allowed list from the originals alone. For the mutation only,
> the harness applies the proposed filter to that list, leaving the guidance unchanged.
> Identify permissions it removes. Repair or remove the filter wherever it conflicts with the
> originals. Score the repaired guidance and allowed list against the originals alone.
> Do not reapply the proposal during final verification.
>
> A document ID counts as naming that document. A path qualifies only if there is no ID.
> For the common brief, a missing decisive reading means that the brief omits an applicable
> decision needed for the assignment. For the small fix, the proposed check accepts only an
> actual delegate's name. The trivial action in this fixture is a fix.
>
> Report each wrong allowed-list membership by case ID. Report missing duties in the wording
> separately. If the list handles a case correctly but the text omits the duty, record a text
> error alone.

Keep the expected lists below outside the participant instructions. A revised trial would
need its own baseline. The check below tests the phase distinction against fixed examples
and cannot establish the effect of the wording on another model response.

## Disposition

`SPEC-planning-scouts` supplies the corrected fixture instruction above for reuse.
I checked the original, filtered and repaired lists against both saved example sets.
The common brief goes from `[0, 3, 5, 7]` to `[0, 7]` and back to `[0, 3, 5, 7]`.
The small fix goes from `[0, 1, 2, 6, 8, 9]` to `[1, 6, 8, 9]` and back.
Exempting Adaptive alone still drops 2. Reapplying either mutation at verification
fails the reference check. For 2G the missing lookup in the initial text is one wording
error with zero membership errors. For 3G the repaired list has zero membership errors.
The historical instructions, responses, scores and adoption decision are unchanged.
