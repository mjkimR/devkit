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
status: open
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
